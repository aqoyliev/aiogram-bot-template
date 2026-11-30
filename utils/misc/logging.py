import logging

LOG_FORMAT = "%(filename)s [LINE:%(lineno)d] #%(levelname)-8s [%(asctime)s]  %(message)s"

logging.basicConfig(
    format=LOG_FORMAT,
    level=logging.INFO,
    # level=logging.DEBUG,  # Switch to another logging level if needed
)
