ZIP ?= input/awesome-scalability.zip
all: ; ./run.sh $(ZIP)
serve: ; cd dist && python3 -m http.server 8080
clean: ; rm -rf build dist/*
.PHONY: all serve clean
