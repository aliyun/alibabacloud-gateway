// This file is auto-generated, don't edit it. Thanks.
package com.aliyun.gateway.oss.util.hcs_mgw_models;

import com.aliyun.tea.*;

public class QueueConfig extends TeaModel {
    /**
     * <p>The access key for the MSMQ.</p>
     * 
     * <strong>example:</strong>
     * <hr>
     */
    @NameInMap("QueueAccessId")
    public String queueAccessId;

    /**
     * <p>The access key for the MSMQ.</p>
     * 
     * <strong>example:</strong>
     * <hr>
     */
    @NameInMap("QueueAccessKey")
    public String queueAccessKey;

    /**
     * <p>The domain name used to access the MSMQ.</p>
     * 
     * <strong>example:</strong>
     * <p>sqs.us-east-1.amazonaws.com</p>
     */
    @NameInMap("QueueDomain")
    public String queueDomain;

    /**
     * <p>The name of the MSMQ.</p>
     * 
     * <strong>example:</strong>
     * <p>MyQueue</p>
     */
    @NameInMap("QueueName")
    public String queueName;

    /**
     * <p>The region where the MSMQ is located.</p>
     * 
     * <strong>example:</strong>
     * <p>us-east-1</p>
     */
    @NameInMap("QueueRegion")
    public String queueRegion;

    /**
     * <p>The MSMQ type. For S3 sources, the value is aws_sqs. For OSS sources, the value is aliyun_smq.</p>
     * 
     * <strong>example:</strong>
     * <p>aws_sqs</p>
     */
    @NameInMap("QueueType")
    public String queueType;

    public static QueueConfig build(java.util.Map<String, ?> map) throws Exception {
        QueueConfig self = new QueueConfig();
        return TeaModel.build(map, self);
    }

    public QueueConfig setQueueAccessId(String queueAccessId) {
        this.queueAccessId = queueAccessId;
        return this;
    }
    public String getQueueAccessId() {
        return this.queueAccessId;
    }

    public QueueConfig setQueueAccessKey(String queueAccessKey) {
        this.queueAccessKey = queueAccessKey;
        return this;
    }
    public String getQueueAccessKey() {
        return this.queueAccessKey;
    }

    public QueueConfig setQueueDomain(String queueDomain) {
        this.queueDomain = queueDomain;
        return this;
    }
    public String getQueueDomain() {
        return this.queueDomain;
    }

    public QueueConfig setQueueName(String queueName) {
        this.queueName = queueName;
        return this;
    }
    public String getQueueName() {
        return this.queueName;
    }

    public QueueConfig setQueueRegion(String queueRegion) {
        this.queueRegion = queueRegion;
        return this;
    }
    public String getQueueRegion() {
        return this.queueRegion;
    }

    public QueueConfig setQueueType(String queueType) {
        this.queueType = queueType;
        return this;
    }
    public String getQueueType() {
        return this.queueType;
    }

}
