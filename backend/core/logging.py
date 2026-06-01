import logging


def configure_logging() -> None:
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    try:
        import structlog

        structlog.configure(
            processors=[
                structlog.contextvars.merge_contextvars,
                structlog.processors.add_log_level,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.JSONRenderer(),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
            cache_logger_on_first_use=True,
        )
    except ModuleNotFoundError:
        logging.getLogger(__name__).info("structlog is not installed; using standard logging")
