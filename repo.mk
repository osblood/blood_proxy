# blood_proxy: the contract is that of hero_proxy, the service has a name of its own.
# The program is hproxy. The service keeps the name blood_proxy.
NAME     = hproxy
CONTRACT = hero_proxy

##@ blood_proxy
.PHONY: happ-check contract-ids
happ-check: ## Check the screens against the service that runs here (first: make run)
	@scripts/happ_check.sh
contract-ids: gen ## Say which method ids differ from those of ../hero_proxy
	@scripts/contract_ids.sh

.PHONY: vfs
vfs: ## Make lib/vfs again from the contract that every service with files has
	@../blood_oschema/target/bin/oschema gen ../hero_lib_osis/services/vfs/oschemas vfs lib/vfs vfs && rm -f lib/vfs/vfs_live.blood

# Both proxies in one container, and the same requests to each.
COMPAT_CMD = $(MAKE) --no-print-directory -C integration_tests/e2e both

.PHONY: manual
manual: ## Make ebook/ from docs/blood_proxy_manual, with the program hdocs
	@hdocs build docs/blood_proxy_manual -f ebook --strict -o ebook --output-name proxy-manual
