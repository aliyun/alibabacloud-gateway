# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import os
import unittest

from Tea.exceptions import TeaException
from alibabacloud_gateway_pop.client import Client
from alibabacloud_gateway_spi.models import (
    AttributeMap,
    InterceptorContext,
    InterceptorContextConfiguration,
    InterceptorContextRequest,
    InterceptorContextResponse,
)


class FixedCredential(object):
    def __init__(self, access_key_id='ak', access_key_secret='secret', security_token=None,
                 type_='access_key', bearer_token=None):
        self._access_key_id = access_key_id
        self._access_key_secret = access_key_secret
        self._security_token = security_token
        self._type = type_
        self._bearer_token = bearer_token

    def get_type(self):
        return self._type

    def get_access_key_id(self):
        return self._access_key_id

    def get_access_key_secret(self):
        return self._access_key_secret

    def get_security_token(self):
        return self._security_token

    def get_bearer_token(self):
        return self._bearer_token


def _request(product_id='ecs'):
    return InterceptorContextRequest(
        headers={},
        query={},
        pathname='/',
        product_id=product_id,
        action='DescribeRegions',
        version='2014-05-26',
        protocol='HTTPS',
        method='POST',
        auth_type='AK',
        body_type='json',
        req_body_type='json',
        credential=FixedCredential(),
        user_agent='py2-test-agent',
    )


def _context(endpoint, region_id):
    return InterceptorContext(
        request=_request(),
        configuration=InterceptorContextConfiguration(region_id=region_id, endpoint=endpoint),
        response=InterceptorContextResponse(),
    )


def _signed_region(client, endpoint, region_id, endpoint_suffix, product_id='ecs'):
    ctx = _context(endpoint, region_id)
    attrs = AttributeMap(key={'endpointSuffix': endpoint_suffix})
    client.modify_request(ctx, attrs)
    authorization = ctx.request.headers['Authorization']
    # Credential=<ak>/<date>/<region>/<product>/<signPrefix>_request
    return authorization.split('Credential=', 1)[1].split('/', 3)[2]


class TestClient(unittest.TestCase):

    def test_canonical_query_and_mixed_case_headers(self):
        client = Client()
        query = {'a-b': '1', 'a/b': '2', 'a': '', 'null': None, 'Signature': 'example'}
        self.assertEqual('Signature=example&a=&a%2Fb=2&a-b=1&null=', client.build_canonicalized_resource(query))
        self.assertEqual('host:example.com\nx-acs-date:date\nx-acs-foo:foo\n',
                         client.build_canonicalized_headers({
                             'Host': ' example.com ', 'x-acs-date': 'date', 'X-Acs-Foo': ' foo ',
                         }))

    def test_validate_signed_headers(self):
        client = Client()
        client.validate_signed_headers(['content-type', 'host', 'x-acs-date'])
        with self.assertRaises(TeaException) as ctx:
            client.validate_signed_headers(['host'])
        self.assertEqual('InvalidSignedHeaders', ctx.exception.code)
        with self.assertRaises(TeaException):
            client.validate_signed_headers(['x-acs-date'])
        with self.assertRaises(TeaException):
            client.validate_signed_headers([])

        signingkey = client.get_signingkey(client._sha_256, 'secret', 'ecs', 'cn-hangzhou', '20240101')
        with self.assertRaises(TeaException):
            client.get_signature('/', 'GET', {}, {'host': 'example.com'}, client._sha_256, '', signingkey)
        self.assertTrue(client.get_signature('/', 'GET', {}, {
            'host': 'example.com',
            'x-acs-date': '2024-01-01T00:00:00Z',
        }, client._sha_256, '', signingkey))

    def test_region_derivation(self):
        client = Client()
        helper = client._get_region_with_suffix
        # Acceptance fixture from the workitem: request-level custom suffix, empty regionId.
        self.assertEqual('ap-jakarta-idpt-2',
                         helper('ecs', 'ecs.ap-jakarta-idpt-2.idptcloud02api.alibaba', '', 'idptcloud02api.alibaba'))
        # Explicit regionId is honored before any host parsing.
        self.assertEqual('cn-shanghai', helper('ecs', 'ecs.cn-hangzhou.aliyuncs.com', 'cn-shanghai', 'aliyuncs.com'))
        # Public cloud default suffix -> region label from host.
        self.assertEqual('cn-hangzhou', helper('ecs', 'ecs.cn-hangzhou.aliyuncs.com', '', 'aliyuncs.com'))
        # aliyuncs.alibaba suffix is stripped like the other languages.
        self.assertEqual('ap-jakarta-idpt-2', helper('ecs', 'ecs.ap-jakarta-idpt-2.aliyuncs.alibaba', '', 'aliyuncs.alibaba'))
        # A default suffix still strips an .aliyuncs.alibaba host (dedup path).
        self.assertEqual('cn-shanghai', helper('ecs', 'ecs.cn-shanghai.aliyuncs.alibaba', '', 'aliyuncs.com'))
        # Port must be removed before parsing the host labels.
        self.assertEqual('cn-hangzhou', helper('ecs', 'ecs.cn-hangzhou.aliyuncs.com:8080', '', 'aliyuncs.com'))
        # Not exactly two labels left -> fall back to 'center'.
        self.assertEqual('center', helper('ecs', 'a.b.example', '', None))
        # Empty product -> 'center' regardless of host.
        self.assertEqual('center', helper('', 'ecs.cn-hangzhou.aliyuncs.com', '', 'aliyuncs.com'))
        # Public get_region keeps its 3-arg contract and uses the instance default suffix.
        self.assertEqual('cn-hangzhou', client.get_region('ecs', 'ecs.cn-hangzhou.aliyuncs.com', ''))
        self.assertEqual('cn-shanghai', client.get_region('ecs', 'ecs.cn-hangzhou.aliyuncs.com', 'cn-shanghai'))

    def test_request_endpoint_suffix_fallback(self):
        client = Client()
        # Attribute suffix wins (and is normalized).
        self.assertEqual('idptcloud02api.alibaba',
                         client._request_endpoint_suffix({'endpointSuffix': ' IDPTCLOUD02API.ALIBABA '}))
        # Blank attribute suffix falls back to the instance default.
        self.assertEqual('aliyuncs.com', client._request_endpoint_suffix({'endpointSuffix': '  '}))
        self.assertEqual('aliyuncs.com', client._request_endpoint_suffix(None))
        # An unset instance default falls back to the public cloud suffix.
        client._endpoint_suffix = ''
        self.assertEqual('aliyuncs.com', client._request_endpoint_suffix(None))
        self.assertEqual('idptcloud02api.alibaba',
                         client._request_endpoint_suffix({'endpointSuffix': 'idptcloud02api.alibaba'}))

    def test_modify_request_signing_region_scope(self):
        previous = os.environ.get('ALIBABA_CLOUD_ENDPOINT_SUFFIX')
        os.environ.pop('ALIBABA_CLOUD_ENDPOINT_SUFFIX', None)
        try:
            client = Client()
            # Acceptance fixture: signing region follows the request suffix, not instance default.
            self.assertEqual('ap-jakarta-idpt-2',
                             _signed_region(client, 'ecs.ap-jakarta-idpt-2.idptcloud02api.alibaba', '',
                                            'idptcloud02api.alibaba'))
            # Explicit regionId wins over the host-derived label.
            self.assertEqual('cn-shanghai',
                             _signed_region(client, 'ecs.cn-hangzhou.aliyuncs.com', 'cn-shanghai', 'aliyuncs.com'))

            # Interleaved requests with different suffixes must not pollute each other.
            first = _context('ecs.ap-jakarta-idpt-2.idptcloud02api.alibaba', '')
            second = _context('ecs.cn-hangzhou.aliyuncs.com', '')
            client.modify_request(first, AttributeMap(key={'endpointSuffix': 'idptcloud02api.alibaba'}))
            client.modify_request(second, AttributeMap(key={'endpointSuffix': 'aliyuncs.com'}))
            self.assertIn('/ap-jakarta-idpt-2/ecs/aliyun_v4_request', first.request.headers['Authorization'])
            self.assertIn('/cn-hangzhou/ecs/aliyun_v4_request', second.request.headers['Authorization'])

            # modify_request must not add or overwrite endpointSuffix on the request AttributeMap.
            attrs = AttributeMap(key={'endpointSuffix': 'idptcloud02api.alibaba'})
            ctx = _context('ecs.ap-jakarta-idpt-2.idptcloud02api.alibaba', '')
            client.modify_request(ctx, attrs)
            self.assertEqual({'endpointSuffix': 'idptcloud02api.alibaba'}, attrs.key)

            # modify_configuration must not backfill endpointSuffix into a plain AttributeMap.
            plain = AttributeMap()
            client.modify_configuration(_context('ecs.cn-hangzhou.aliyuncs.com', 'cn-hangzhou'), plain)
            self.assertTrue(plain.key is None or 'endpointSuffix' not in plain.key)
        finally:
            if previous is None:
                os.environ.pop('ALIBABA_CLOUD_ENDPOINT_SUFFIX', None)
            else:
                os.environ['ALIBABA_CLOUD_ENDPOINT_SUFFIX'] = previous


if __name__ == '__main__':
    unittest.main()
