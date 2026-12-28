setup: build
	mkdir -p ~/.local/share/nvim/site/parser
	mkdir -p ~/.local/share/nvim/site/queries
	ln -snf $(PWD)/plugins ~/.local/share/nvim/plugins
	cp -rf $(PWD)/tree-sitter/queries/. ~/.local/share/nvim/site/queries
	cp $(PWD)/tree-sitter/parser/*.so ~/.local/share/nvim/site/parser

build:
	cd tree-sitter && python setup.py
