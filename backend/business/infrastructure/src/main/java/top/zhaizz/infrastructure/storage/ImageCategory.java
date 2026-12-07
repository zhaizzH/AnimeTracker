package top.zhaizz.infrastructure.storage;

public enum ImageCategory {

    AVATAR("avatars"),

    COVER("covers");

    private final String directory;

    ImageCategory(String directory) {
        this.directory = directory;
    }

    public String getDirectory() {
        return directory;
    }
}
