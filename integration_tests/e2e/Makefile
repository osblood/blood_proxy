# Tests in containers: whole Heroes of their own, made and driven by the flows here (skill: blood_e2e).
SHELL := /usr/bin/env bash -eu -o pipefail
ROOT := $(abspath ../..)
.PHONY: both performance build
both: build ## Both proxies beside each other: the same requests, and the answers compared. Half a minute
	@lab test --hflow --scenario both_proxies $(ROOT)
performance: build ## Both proxies under the same load, about 4 minutes; writes docs/performance.md
	@python3 performance/report.py
build:
	@$(MAKE) --no-print-directory -C $(ROOT) release
	@cc -O2 -Wall -pthread performance/load.c -o $(ROOT)/target/load
