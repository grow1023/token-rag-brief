# token-rag-brief
.DEFAULT_GOAL := test
.PHONY: build test

build: ## Rebuild index.html from src/
	python3 -I tools/build.py

test: ## Run the master gate (two checks need local scripts; TRB_SKIP_CANON=1 skips them)
	bash gates/verify_token_rag_brief.sh
