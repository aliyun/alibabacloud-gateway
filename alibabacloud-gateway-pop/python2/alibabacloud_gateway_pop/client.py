# -*- coding: utf-8 -*-
# This file is auto-generated, don't edit it. Thanks.
from __future__ import unicode_literals

import os

from alibabacloud_darabonba_encode_util.encoder import Encoder
from Tea.exceptions import TeaException
from alibabacloud_darabonba_signature_util.signer import Signer
from Tea.core import TeaCore
from Tea.converter import TeaConverter

from alibabacloud_gateway_spi.client import Client as SPIClient
from alibabacloud_openapi_util.client import Client as OpenApiUtilClient
from alibabacloud_tea_util.client import Client as UtilClient
from alibabacloud_darabonba_string.client import Client as StringClient
from alibabacloud_endpoint_util.client import Client as EndpointUtilClient
from alibabacloud_darabonba_array.client import Client as ArrayClient


class Client(SPIClient):
    _sha_256 = None  # type: str
    _sm_3 = None  # type: str
    _endpoint_suffix = None  # type: str

    def __init__(self):
        super(Client, self).__init__()
        self._sha_256 = 'ACS4-HMAC-SHA256'
        self._sm_3 = 'ACS4-HMAC-SM3'
        self._endpoint_suffix = 'aliyuncs.com'

    def modify_configuration(self, context, attribute_map):
        request = context.request
        config = context.configuration
        endpoint_suffix = self._resolve_endpoint_suffix(getattr(attribute_map, 'key', None))
        config.endpoint = self._get_endpoint_with_suffix(request.product_id, config.region_id, config.endpoint_rule, config.network, config.suffix, config.endpoint_map, config.endpoint, endpoint_suffix)

    def _resolve_endpoint_suffix(self, attributes):
        if not UtilClient.is_unset(attributes):
            suffix = self._checked_endpoint_suffix(attributes.get('endpointSuffix'))
            if not UtilClient.empty(suffix):
                return suffix
        env_suffix = self._checked_endpoint_suffix(os.environ.get('ALIBABA_CLOUD_ENDPOINT_SUFFIX'))
        if env_suffix:
            return env_suffix
        return 'aliyuncs.com'

    def _request_endpoint_suffix(self, attributes):
        if not UtilClient.is_unset(attributes):
            suffix = self._checked_endpoint_suffix(attributes.get('endpointSuffix'))
            if not UtilClient.empty(suffix):
                return suffix
        fallback = self._checked_endpoint_suffix(self._endpoint_suffix)
        return fallback if fallback else 'aliyuncs.com'

    def _checked_endpoint_suffix(self, suffix):
        if suffix is None:
            return ''
        suffix = suffix.strip().lower()
        if suffix == '':
            return ''
        return suffix

    def _with_endpoint_suffix(self, endpoint, endpoint_suffix=None):
        suffix = self._endpoint_suffix if endpoint_suffix is None else endpoint_suffix
        suffix = self._checked_endpoint_suffix(suffix) or 'aliyuncs.com'
        if not endpoint or suffix == 'aliyuncs.com':
            return endpoint
        old = '.aliyuncs.com'
        if endpoint.endswith(old):
            return endpoint[:-len(old)] + '.' + suffix
        return endpoint

    def modify_request(self, context, attribute_map):
        request = context.request
        config = context.configuration
        date = OpenApiUtilClient.get_timestamp()
        request.headers = TeaCore.merge({
            'host': config.endpoint,
            'x-acs-version': request.version,
            'x-acs-action': request.action,
            'user-agent': request.user_agent,
            'x-acs-date': date,
            'x-acs-signature-nonce': UtilClient.get_nonce(),
            'accept': 'application/json'
        }, request.headers)
        signature_algorithm = UtilClient.default_string(request.signature_algorithm, self._sha_256)
        hashed_request_payload = Encoder.hex_encode(Encoder.hash(UtilClient.to_bytes(''), signature_algorithm))
        if not UtilClient.is_unset(request.stream):
            tmp = UtilClient.read_as_bytes(request.stream)
            hashed_request_payload = Encoder.hex_encode(Encoder.hash(tmp, signature_algorithm))
            request.stream = tmp
            request.headers['content-type'] = 'application/octet-stream'
        else:
            if not UtilClient.is_unset(request.body):
                if UtilClient.equal_string(request.req_body_type, 'json'):
                    json_obj = UtilClient.to_jsonstring(request.body)
                    hashed_request_payload = Encoder.hex_encode(Encoder.hash(UtilClient.to_bytes(json_obj), signature_algorithm))
                    request.stream = json_obj
                    request.headers['content-type'] = 'application/json; charset=utf-8'
                else:
                    m = UtilClient.assert_as_map(request.body)
                    form_obj = OpenApiUtilClient.to_form(m)
                    hashed_request_payload = Encoder.hex_encode(Encoder.hash(UtilClient.to_bytes(form_obj), signature_algorithm))
                    request.stream = form_obj
                    request.headers['content-type'] = 'application/x-www-form-urlencoded'
        if UtilClient.equal_string(signature_algorithm, self._sm_3):
            request.headers['x-acs-content-sm3'] = hashed_request_payload
        else:
            request.headers['x-acs-content-sha256'] = hashed_request_payload
        if not UtilClient.equal_string(request.auth_type, 'Anonymous'):
            credential = request.credential
            if UtilClient.is_unset(credential):
                raise TeaException({
                    'code': 'ParameterMissing',
                    'message': "'config.credential' can not be unset"
                })
            auth_type = credential.get_type()
            if UtilClient.equal_string(auth_type, 'bearer'):
                bearer_token = credential.get_bearer_token()
                request.headers['x-acs-bearer-token'] = bearer_token
                request.headers['Authorization'] = 'Bearer %s' % TeaConverter.to_unicode(bearer_token)
            else:
                access_key_id = credential.get_access_key_id()
                access_key_secret = credential.get_access_key_secret()
                security_token = credential.get_security_token()
                if not UtilClient.empty(security_token):
                    request.headers['x-acs-accesskey-id'] = access_key_id
                    request.headers['x-acs-security-token'] = security_token
                date_new = StringClient.sub_string(date, 0, 10)
                date_new = StringClient.replace(date_new, '-', '', None)
                region = self._get_region_with_suffix(request.product_id, config.endpoint, config.region_id, self._request_endpoint_suffix(getattr(attribute_map, 'key', None)))
                signingkey = self.get_signingkey(signature_algorithm, access_key_secret, request.product_id, region, date_new)
                request.headers['Authorization'] = self.get_authorization(request.pathname, request.method, request.query, request.headers, signature_algorithm, hashed_request_payload, access_key_id, signingkey, request.product_id, region, date_new)

    def modify_response(self, context, attribute_map):
        request = context.request
        response = context.response
        if UtilClient.is_4xx(response.status_code) or UtilClient.is_5xx(response.status_code):
            _res = UtilClient.read_as_json(response.body)
            err = UtilClient.assert_as_map(_res)
            request_id = self.default_any(err.get('RequestId'), err.get('requestId'))
            if not UtilClient.is_unset(response.headers.get('x-acs-request-id')):
                request_id = response.headers.get('x-acs-request-id')
            err['statusCode'] = response.status_code
            raise TeaException({
                'code': '%s' % TeaConverter.to_unicode(self.default_any(err.get('Code'), err.get('code'))),
                'message': 'code: %s, %s request id: %s' % (TeaConverter.to_unicode(response.status_code), TeaConverter.to_unicode(self.default_any(err.get('Message'), err.get('message'))), TeaConverter.to_unicode(request_id)),
                'data': err,
                'description': '%s' % TeaConverter.to_unicode(self.default_any(err.get('Description'), err.get('description'))),
                'accessDeniedDetail': self.default_any(err.get('AccessDeniedDetail'), err.get('accessDeniedDetail'))
            })
        if UtilClient.equal_number(response.status_code, 204):
            UtilClient.read_as_string(response.body)
        elif UtilClient.equal_string(request.body_type, 'binary'):
            response.deserialized_body = response.body
        elif UtilClient.equal_string(request.body_type, 'byte'):
            byt = UtilClient.read_as_bytes(response.body)
            response.deserialized_body = byt
        elif UtilClient.equal_string(request.body_type, 'string'):
            str = UtilClient.read_as_string(response.body)
            response.deserialized_body = str
        elif UtilClient.equal_string(request.body_type, 'json'):
            obj = UtilClient.read_as_json(response.body)
            res = UtilClient.assert_as_map(obj)
            response.deserialized_body = res
        elif UtilClient.equal_string(request.body_type, 'array'):
            arr = UtilClient.read_as_json(response.body)
            response.deserialized_body = arr
        else:
            response.deserialized_body = UtilClient.read_as_string(response.body)

    def get_endpoint(self, product_id, region_id, endpoint_rule, network, suffix, endpoint_map, endpoint):
        return self._get_endpoint_with_suffix(product_id, region_id, endpoint_rule, network, suffix, endpoint_map, endpoint, self._endpoint_suffix)

    def _get_endpoint_with_suffix(self, product_id, region_id, endpoint_rule, network, suffix, endpoint_map, endpoint, endpoint_suffix):
        if not UtilClient.empty(endpoint):
            return self._with_endpoint_suffix(endpoint, endpoint_suffix)
        if not UtilClient.is_unset(endpoint_map) and not UtilClient.empty(endpoint_map.get(region_id)):
            return self._with_endpoint_suffix(endpoint_map.get(region_id), endpoint_suffix)
        return self._with_endpoint_suffix(EndpointUtilClient.get_endpoint_rules(product_id, region_id, endpoint_rule, network, suffix), endpoint_suffix)

    def default_any(self, input_value, default_value):
        if UtilClient.is_unset(input_value):
            return default_value
        return input_value

    def get_authorization(self, pathname, method, query, headers, signature_algorithm, payload, ak, signingkey, product, region, date):
        signature = self.get_signature(pathname, method, query, headers, signature_algorithm, payload, signingkey)
        signed_headers = self.get_signed_headers(headers)
        signed_headers_str = ArrayClient.join(signed_headers, ';')
        return '%s Credential=%s/%s/%s/%s/aliyun_v4_request,SignedHeaders=%s,Signature=%s' % (TeaConverter.to_unicode(signature_algorithm), TeaConverter.to_unicode(ak), TeaConverter.to_unicode(date), TeaConverter.to_unicode(region), TeaConverter.to_unicode(product), TeaConverter.to_unicode(signed_headers_str), TeaConverter.to_unicode(signature))

    def get_signature(self, pathname, method, query, headers, signature_algorithm, payload, signingkey):
        canonical_uri = '/'
        if not UtilClient.empty(pathname):
            canonical_uri = pathname
        string_to_sign = ''
        canonicalized_resource = self.build_canonicalized_resource(query)
        canonicalized_headers = self.build_canonicalized_headers(headers)
        signed_headers = self.get_signed_headers(headers)
        self.validate_signed_headers(signed_headers)
        signed_headers_str = ArrayClient.join(signed_headers, ';')
        string_to_sign = '%s\n%s\n%s\n%s\n%s\n%s' % (TeaConverter.to_unicode(method), TeaConverter.to_unicode(canonical_uri), TeaConverter.to_unicode(canonicalized_resource), TeaConverter.to_unicode(canonicalized_headers), TeaConverter.to_unicode(signed_headers_str), TeaConverter.to_unicode(payload))
        hex = Encoder.hex_encode(Encoder.hash(UtilClient.to_bytes(string_to_sign), signature_algorithm))
        string_to_sign = '%s\n%s' % (TeaConverter.to_unicode(signature_algorithm), TeaConverter.to_unicode(hex))
        signature = UtilClient.to_bytes('')
        if UtilClient.equal_string(signature_algorithm, self._sha_256):
            signature = Signer.hmac_sha256sign_by_bytes(string_to_sign, signingkey)
        elif UtilClient.equal_string(signature_algorithm, self._sm_3):
            signature = Signer.hmac_sm3sign_by_bytes(string_to_sign, signingkey)
        return Encoder.hex_encode(signature)

    def get_signingkey(self, signature_algorithm, secret, product, region, date):
        sc_1 = 'aliyun_v4%s' % TeaConverter.to_unicode(secret)
        sc_2 = UtilClient.to_bytes('')
        if UtilClient.equal_string(signature_algorithm, self._sha_256):
            sc_2 = Signer.hmac_sha256sign(date, sc_1)
        elif UtilClient.equal_string(signature_algorithm, self._sm_3):
            sc_2 = Signer.hmac_sm3sign(date, sc_1)
        sc_3 = UtilClient.to_bytes('')
        if UtilClient.equal_string(signature_algorithm, self._sha_256):
            sc_3 = Signer.hmac_sha256sign_by_bytes(region, sc_2)
        elif UtilClient.equal_string(signature_algorithm, self._sm_3):
            sc_3 = Signer.hmac_sm3sign_by_bytes(region, sc_2)
        sc_4 = UtilClient.to_bytes('')
        if UtilClient.equal_string(signature_algorithm, self._sha_256):
            sc_4 = Signer.hmac_sha256sign_by_bytes(product, sc_3)
        elif UtilClient.equal_string(signature_algorithm, self._sm_3):
            sc_4 = Signer.hmac_sm3sign_by_bytes(product, sc_3)
        hmac = UtilClient.to_bytes('')
        if UtilClient.equal_string(signature_algorithm, self._sha_256):
            hmac = Signer.hmac_sha256sign_by_bytes('aliyun_v4_request', sc_4)
        elif UtilClient.equal_string(signature_algorithm, self._sm_3):
            hmac = Signer.hmac_sm3sign_by_bytes('aliyun_v4_request', sc_4)
        return hmac

    def get_region(self, product, endpoint, region_id):
        return self._get_region_with_suffix(product, endpoint, region_id, self._endpoint_suffix)

    def _host_without_domain(self, host, suffix):
        seen = set()
        for domain in (suffix, 'aliyuncs.com', 'aliyuncs.alibaba'):
            if UtilClient.empty(domain) or domain in seen:
                continue
            seen.add(domain)
            needle = '.' + domain
            if host.endswith(needle):
                return host[:-len(needle)]
        return host

    def _get_region_with_suffix(self, product, endpoint, region_id, endpoint_suffix):
        if not UtilClient.empty(region_id):
            return region_id
        region = 'center'
        if UtilClient.empty(product) or UtilClient.empty(endpoint):
            return region
        without_port = endpoint.split(':', 1)[0]
        pre_region = self._host_without_domain(without_port, endpoint_suffix)
        nodes = pre_region.split('.')
        if len(nodes) == 2:
            region = nodes[1]
        return region

    def build_canonicalized_resource(self, query):
        encoded = {}
        for key, value in (query or {}).items():
            encoded_key = TeaConverter.to_unicode(Encoder.percent_encode(key))
            encoded[encoded_key] = TeaConverter.to_unicode(Encoder.percent_encode(value if value is not None else ''))
        return '&'.join('%s=%s' % (key, encoded[key]) for key in sorted(encoded))

    def build_canonicalized_headers(self, headers):
        normalized = {}
        for key, value in sorted(headers.items()):
            if value is not None:
                lower_key = key.lower()
                if lower_key == 'host' and lower_key in normalized and key != lower_key:
                    continue
                if lower_key == 'host':
                    normalized[lower_key] = []
                normalized.setdefault(lower_key, []).append(TeaConverter.to_unicode(StringClient.trim(value)))
        return ''.join('%s:%s\n' % (key, ','.join(normalized[key])) for key in self.get_signed_headers(headers))

    def validate_signed_headers(self, signed_headers):
        if not ArrayClient.contains(signed_headers, 'host') or not ArrayClient.contains(signed_headers, 'x-acs-date'):
            raise TeaException({
                'code': 'InvalidSignedHeaders',
                'message': 'signed headers must include host and x-acs-date'
            })

    def get_signed_headers(self, headers):
        keys = set(key.lower() for key, value in headers.items() if value is not None)
        return sorted(key for key in keys if key.startswith('x-acs-') or key in ('host', 'content-type'))
