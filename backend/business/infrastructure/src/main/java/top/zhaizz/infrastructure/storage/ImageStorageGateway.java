package top.zhaizz.infrastructure.storage;

import org.springframework.web.multipart.MultipartFile;

public interface ImageStorageGateway {

    String upload(MultipartFile file, ImageCategory category);
}
