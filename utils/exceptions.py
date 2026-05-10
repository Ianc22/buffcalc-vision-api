class SummaryPipelineError(Exception):
    """Base class for all summary pipeline errors."""
    pass


class RatioBlockNotFound(SummaryPipelineError):
    """Raised when the casualty ratio block cannot be located."""
    pass


class HeaderBottomNotFound(SummaryPipelineError):
    """Raised when the header bottom boundary cannot be detected."""
    pass


class BannerEdgeDetectionError(SummaryPipelineError):
    """Raised when banner edges cannot be determined."""
    pass


class TableTopNotFound(SummaryPipelineError):
    """Raised when the table top boundary cannot be located."""
    pass


class TableParsingError(SummaryPipelineError):
    """Raised when the table cannot be parsed into rows/columns."""
    pass
