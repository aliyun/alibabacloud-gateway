using System;
using System.Collections.Generic;
using System.Reflection;
using System.Threading.Tasks;
using AlibabaCloud.GatewayPop;
using AlibabaCloud.GatewaySpi.Models;
using Aliyun.Credentials.Models;
using Xunit;

namespace tests
{
    /// <summary>
    /// Regression coverage for "request-scoped EndpointSuffix drives the V4 signing region".
    /// The previous C# suite only asserted the standard cn-hangzhou domain, which is
    /// derivable from the built-in fallbacks and therefore cannot distinguish the fix
    /// from the buggy instance-field behaviour.
    /// </summary>
    public class EndpointSuffixSigningTest
    {
        private static readonly MethodInfo RequestEndpointSuffix = typeof(Client).GetMethod(
            "RequestEndpointSuffix", BindingFlags.Instance | BindingFlags.NonPublic);

        private sealed class EmptySuffixClient : Client
        {
            public EmptySuffixClient()
            {
                this._endpointSuffix = "";
            }
        }

        private static Aliyun.Credentials.Client AccessKey()
        {
            return new Aliyun.Credentials.Client(new Config
            {
                Type = "access_key",
                AccessKeyId = "ak",
                AccessKeySecret = "secret"
            });
        }

        private static InterceptorContext.InterceptorContextRequest Request()
        {
            return new InterceptorContext.InterceptorContextRequest
            {
                Headers = new Dictionary<string, string>(),
                Query = new Dictionary<string, string>(),
                Pathname = "/",
                ProductId = "ecs",
                Action = "DescribeRegions",
                Version = "2014-05-26",
                Protocol = "HTTPS",
                Method = "POST",
                AuthType = "AK",
                BodyType = "json",
                ReqBodyType = "json",
                Credential = AccessKey(),
                UserAgent = "test-agent"
            };
        }

        private static InterceptorContext Context(string endpoint, string regionId)
        {
            return new InterceptorContext
            {
                Request = Request(),
                Configuration = new InterceptorContext.InterceptorContextConfiguration
                {
                    RegionId = regionId,
                    Endpoint = endpoint
                },
                Response = new InterceptorContext.InterceptorContextResponse()
            };
        }

        [Theory]
        [InlineData(false)]
        [InlineData(true)]
        public void CustomEndpointSuffixDrivesSigningRegion(bool asyncCall)
        {
            const string domain = "ecs-vpc.ap-jakarta-idpt-2.idptcloud02api.alibaba";
            const string suffix = "idptcloud02api.alibaba";
            var client = new Client();
            var context = Context(domain, "");
            var attributes = new AttributeMap
            {
                Key = new Dictionary<string, string> { { "endpointSuffix", suffix } }
            };

            if (asyncCall)
            {
                client.ModifyConfigurationAsync(context, attributes).GetAwaiter().GetResult();
                Assert.Equal(suffix, attributes.Key["endpointSuffix"]);
                client.ModifyRequestAsync(context, attributes).GetAwaiter().GetResult();
            }
            else
            {
                client.ModifyConfiguration(context, attributes);
                Assert.Equal(suffix, attributes.Key["endpointSuffix"]);
                client.ModifyRequest(context, attributes);
            }

            // Endpoint is preserved because the custom domain does not end with .aliyuncs.com.
            Assert.Equal(domain, context.Configuration.Endpoint);
            Assert.Equal(domain, context.Request.Headers["host"]);
            // The signing region must come from the request-scoped suffix, not the
            // instance default (aliyuncs.com), which would yield "center".
            Assert.Contains("/ap-jakarta-idpt-2/ecs/aliyun_v4_request", context.Request.Headers["Authorization"]);
        }

        [Fact]
        public void ConfigurationDoesNotBackfillAttributeMap()
        {
            var client = new Client();
            var context = Context("ecs.cn-hangzhou.aliyuncs.com", "");
            var attributes = new AttributeMap();

            client.ModifyConfiguration(context, attributes);

            Assert.True(attributes.Key == null || !attributes.Key.ContainsKey("endpointSuffix"));
        }

        [Fact]
        public void RequestEndpointSuffixFallsBackToInstanceThenDefault()
        {
            var client = new Client();

            // No attributes: fall back to the instance suffix.
            Assert.Equal("aliyuncs.com", (string)RequestEndpointSuffix.Invoke(client, new object[] { null }));

            // Attribute present but normalises to empty: fall through to the instance suffix.
            var blank = new Dictionary<string, string> { { "endpointSuffix", "   " } };
            Assert.Equal("aliyuncs.com", (string)RequestEndpointSuffix.Invoke(client, new object[] { blank }));

            // Non-empty attribute is normalised (trim + lower invariant).
            var custom = new Dictionary<string, string> { { "endpointSuffix", "  EXAMPLE.NET " } };
            Assert.Equal("example.net", (string)RequestEndpointSuffix.Invoke(client, new object[] { custom }));

            // Empty instance suffix falls back to the built-in default.
            var emptyInstance = new EmptySuffixClient();
            Assert.Equal("aliyuncs.com", (string)RequestEndpointSuffix.Invoke(emptyInstance, new object[] { null }));
        }
    }
}
