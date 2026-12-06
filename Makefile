PYTHON ?= python3

.PHONY: all check package install uninstall
all: check package
check:
	$(PYTHON) scripts/check.py
package: check
	$(PYTHON) scripts/package.py
install:
	./install.sh
uninstall:
	$(PYTHON) scripts/manage.py uninstall
