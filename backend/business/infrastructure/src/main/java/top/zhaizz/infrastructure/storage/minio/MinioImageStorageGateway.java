package top.zhaizz.infrastructure.storage.minio;

import io.minio.MinioClient;
import io.minio.PutObjectArgs;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.multipart.MultipartFile;
import top.zhaizz.common.constant.ErrorType;
import top.zhaizz.common.exception.BizException;
import top.zhaizz.infrastructure.storage.ImageCategory;
import top.zhaizz.infrastructure.storage.ImageStorageGateway;

import java.util.Map;
import java.util.UUID;

@Component
public class MinioImageStorageGateway implements ImageStorageGateway {

    private static final Logger log = LoggerFactory.getLogger(MinioImageStorageGateway.class);

    private static final Map<String, String> EXTENSIONS = Map.of(
            "image/jpeg", "jpg",
            "image/png", "png",
            "image/webp", "webp");

    private final MinioClient minioClient;

    private final MinioProperties minioProperties;

    public MinioImageStorageGateway(MinioClient minioClient, MinioProperties minioProperties) {
        this.minioClient = minioClient;
        this.minioProperties = minioProperties;
    }

    @Override
    public String upload(MultipartFile file, ImageCategory category) {
        String contentType = file.getContentType();
        String extension = contentType == null ? null : EXTENSIONS.get(contentType);
        if (extension == null) {
            throw new BizException(ErrorType.BAD_REQUEST, "仅支持 JPG/PNG/WebP 格式的图片");
        }

        String objectName = category.getDirectory() + "/" + UUID.randomUUID() + "." + extension;
        try {
            minioClient.putObject(PutObjectArgs.builder()
                    .bucket(minioProperties.getBucket())
                    .object(objectName)
                    .stream(file.getInputStream(), file.getSize(), -1)
                    .contentType(contentType)
                    .build());
            return publicUrl(objectName);
        } catch (Exception exception) {
            log.error("文件上传失败", exception);
            throw new BizException(ErrorType.INTERNAL_ERROR, "文件上传失败");
        }
    }

    private String publicUrl(String objectName) {
        String baseUrl = minioProperties.getPublicBaseUrl();
        if (baseUrl != null && !baseUrl.isBlank()) {
            return stripTrailingSlash(baseUrl) + "/" + objectName;
        }
        return stripTrailingSlash(minioProperties.getEndpoint()) + "/" + minioProperties.getBucket() + "/" + objectName;
    }

    private static String stripTrailingSlash(String value) {
        return value == null ? null : value.replaceAll("/+$", "");
    }
}
