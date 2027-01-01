import logging

from ezplog import Ezpl

ezpl = Ezpl(log_file="app.log", log_level="DEBUG")
printer = ezpl.get_printer()
logger = ezpl.get_logger()

printer.system("Nightly import")
logger.info("Import started")

with printer.manage_indent():
    printer.detect("3 files in inbox/")
    printer.debug("empty.csv has no rows, skipped")

# A library that only knows the standard logging module.
logging.getLogger("vendor.http").warning("Slow response: 2.4 s")

printer.print_table(
    [
        {"File": "orders.csv", "Rows": 1840},
        {"File": "clients.csv", "Rows": 312},
    ],
    title="Imported files",
)

printer.success("2152 rows imported")
logger.success("2152 rows imported")
