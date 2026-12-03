### 2026-12-03 Version 0.1.8

* Resolve the POP V4 signing region from the request `endpointSuffix` (falling back to the instance suffix, then `aliyuncs.com`) instead of always defaulting to `aliyuncs.com`, so a custom endpoint domain no longer signs with region `center`.
* Read the suffix from the request only and do not write it back to the shared gateway configuration.

### 2026-11-24 Version 0.1.7

* Allow any domain as `endpointSuffix`. Do not reject values other than `aliyuncs.com` or `aliyuncs.alibaba`.

### 2026-11-10 Version 0.1.6

* Fix POP V4 query signing by percent-encoding parameter names and values before sorting by the encoded names.

### 2026-11-05 Version 0.1.5

* Sign POP V4 without endpoint-util, openapi-util, tea-util, or tea-xml.
* Keep the compiler target at 1.7. The supported runtime remains JDK 8 and later.
* Parse POP error XML inside the gateway. SM3 still uses `org.bouncycastle:bcprov-jdk18on`.
* Depend on `com.aliyun:tea` 1.4.2.
* Read the endpoint suffix from the request, then `ALIBABA_CLOUD_ENDPOINT_SUFFIX`, otherwise `aliyuncs.com`.
* Rewrite only a generated host that ends in `.aliyuncs.com`. A caller-supplied endpoint and an endpointMap entry stay unchanged.
* Reject a suffix other than `aliyuncs.com` or `aliyuncs.alibaba`.
* Keep signature prefixes on the request. When the request omits them, use `ACS4-` and `aliyun_v4`.
