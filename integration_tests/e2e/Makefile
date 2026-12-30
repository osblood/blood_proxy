# Tests in containers: whole Heroes of their own, made and driven by the flows here (skill: blood_e2e).
SHELL := /usr/bin/env bash -eu -o pipefail
ROOT := $(abspath ../..)
PEBBLE := ghcr.io/letsencrypt/pebble@sha256:0c81f05db371f436c97fb894bd6d2ab8fc9c8e2ce40f8bef8a8e15941bcd75ef
.PHONY: both certificates performance build pebble
both: build ## Both proxies beside each other: the same requests, and the answers compared. Half a minute
	@lab test --hflow --scenario both_proxies $(ROOT)
certificates: build pebble ## Certificates from the test server of Let's Encrypt, to the renewal. Two minutes
	@lab test --hflow --scenario certificates $(ROOT)
pebble: ## Pebble, the test server of Let's Encrypt, out of its own image
	@test -x $(ROOT)/target/pebble/pebble || { mkdir -p $(ROOT)/target/pebble; id=$$(podman create $(PEBBLE)); \
	  podman cp $$id:/app $(ROOT)/target/pebble/pebble; podman cp $$id:/test/certs/pebble.minica.pem $(ROOT)/target/pebble/ca.pem; \
	  podman cp $$id:/test/certs/localhost/cert.pem $(ROOT)/target/pebble/cert.pem; podman cp $$id:/test/certs/localhost/key.pem $(ROOT)/target/pebble/key.pem; podman rm $$id >/dev/null; }
performance: build ## Both proxies under the same load, about 4 minutes; writes docs/performance.md
	@python3 performance/report.py
build:
	@$(MAKE) --no-print-directory -C $(ROOT) release
	@cc -O2 -Wall -pthread performance/load.c -o $(ROOT)/target/load
