package top.zhaizz.infrastructure;

import io.minio.MinioClient;
import io.minio.PutObjectArgs;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.mock.web.MockMultipartFile;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.infrastructure.storage.ImageCategory;
import top.zhaizz.infrastructure.storage.minio.MinioConfig;
import top.zhaizz.infrastructure.storage.minio.MinioImageStorageGateway;
import top.zhaizz.infrastructure.storage.minio.MinioProperties;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class MinioGatewayTest {

    @Test
    void uploadsIntoCategoryWithGeneratedName() throws Exception {
        MinioClient client = mock(MinioClient.class);
        MinioProperties properties = properties();
        var gateway = new MinioImageStorageGateway(client, properties);
        String url = gateway.upload(new MockMultipartFile("file", "unsafe.png", "image/png", new byte[]{1}), ImageCategory.AVATAR);
        ArgumentCaptor<PutObjectArgs> args = ArgumentCaptor.forClass(PutObjectArgs.class);
        verify(client).putObject(args.capture());
        assertEquals("images", args.getValue().bucket());
        assertTrue(args.getValue().object().matches("avatars/[0-9a-f-]+\\.png"));
        assertEquals("http://storage/images/" + args.getValue().object(), url);
    }

    @Test
    void rejectsUnsupportedTypeAndMapsUploadFailure() throws Exception {
        MinioClient client = mock(MinioClient.class);
        var gateway = new MinioImageStorageGateway(client, properties());
        assertThrows(BizException.class, () -> gateway.upload(new MockMultipartFile("file", "a.gif", "image/gif", new byte[]{1}), ImageCategory.COVER));
        verifyNoInteractions(client);
        when(client.putObject(any(PutObjectArgs.class))).thenThrow(new IllegalStateException("offline"));
        assertEquals("文件上传失败", assertThrows(BizException.class, () -> gateway.upload(new MockMultipartFile("file", "a.png", "image/png", new byte[]{1}), ImageCategory.COVER)).getMessage());
    }

    @Test
    void bucketFailureDoesNotAbortStartup() throws Exception {
        MinioClient client = mock(MinioClient.class);
        when(client.bucketExists(any())).thenThrow(new IllegalStateException("offline"));
        assertFalse(new MinioConfig(properties()).initMinioBucket(client));
    }

    private MinioProperties properties() {
        MinioProperties properties = new MinioProperties();
        properties.setEndpoint("http://storage");
        properties.setBucket("images");
        return properties;
    }

    @Test
    void uploadUsesPublicBaseUrlWhenConfigured() throws Exception {
        MinioClient client = mock(MinioClient.class);
        MinioProperties properties = properties();
        properties.setPublicBaseUrl("http://104.208.115.195/media/");
        var gateway = new MinioImageStorageGateway(client, properties);
        String url = gateway.upload(new MockMultipartFile("file", "a.png", "image/png", new byte[]{1}), ImageCategory.COVER);
        assertTrue(url.startsWith("http://104.208.115.195/media/covers/"), url);
        assertFalse(url.contains("//media//"), url);
        assertFalse(url.contains("images/"), "反代前缀已含桶映射，不应再拼桶名: " + url);
    }
}
