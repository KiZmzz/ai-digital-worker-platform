.PHONY: validate zip backend-test frontend-build

validate:
	python3 scripts/validate_static.py

backend-test:
	cd backend && pytest

frontend-build:
	cd frontend && npm run build

zip:
	python3 scripts/package_zip.py

