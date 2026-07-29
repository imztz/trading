"""数据层异常定义."""


class DataVendorError(Exception):
    """数据供应商基础异常."""


class DataUnavailableError(DataVendorError):
    """数据不可用（无数据或获取失败）."""


class DataStaleError(DataVendorError):
    """数据陈旧（超过允许时间范围）."""


class VendorNotConfiguredError(DataVendorError):
    """供应商未配置."""


class VendorRateLimitError(DataVendorError):
    """供应商速率限制."""
