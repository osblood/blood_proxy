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
