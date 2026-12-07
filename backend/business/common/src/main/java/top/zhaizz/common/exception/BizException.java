package top.zhaizz.common.exception;

import top.zhaizz.common.constant.ErrorType;

public class BizException extends RuntimeException {

    private final int code;

    private final Object data;

    public BizException(ErrorType errorType) {
        super(errorType.getMessage());
        this.code = errorType.getCode();
        this.data = null;
    }

    public BizException(ErrorType errorType, String message) {
        super(message);
        this.code = errorType.getCode();
        this.data = null;
    }

    public BizException(ErrorType errorType, String message, Object data) {
        super(message);
        this.code = errorType.getCode();
        this.data = data;
    }

    public int getCode() {
        return this.code;
    }

    public Object getData() {
        return this.data;
    }
}
