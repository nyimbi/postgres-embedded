# dict_xsyn

<!-- --8<-- [start:body] -->
Text search dictionary for synonyms.

## What it is

`dict_xsyn` adds a text search template, `xsyn_template`, that expands a word
into a list of synonyms read from a rules file. A dictionary built on that
template returns the word plus its synonyms for each matching token. Full text
search then indexes all of them, so a query for any one of the words finds the
document.

## When to use it

Use it when people write the same thing in different ways: abbreviations,
alternative names, or product codes with a common label. The synonym list is a
plain text file, so you can change it without changing the schema or the
indexed data. For words with no synonyms, the dictionary returns nothing and
the next dictionary in the configuration takes over.

## What the recipe does

1. Creates the extension, which provides `xsyn_template`.
2. Creates the dictionary `xsyn_dict` from `xsyn_sample`, a rules file that
   ships in the server's `tsearch_data` directory. It then builds a text search
   configuration named `syn` that copies `simple`, maps ASCII words to
   `xsyn_dict` first, and falls back to `simple`. It also creates a table
   `papers` with two short documents.
3. Runs `ts_lexize('xsyn_dict', 'supernova')`. The rules file has the line
   `supernova sn sne 1987a`, so the result is those four words.
4. Searches `papers` for `sne` with `to_tsvector` and `to_tsquery` under the
   `syn` configuration. Only document 1 matches, because only it mentions
   supernova.

Each check sits in an `assert`, so the recipe fails if the synonyms or the
match differ.

## Things to know

- A text search configuration maps token types, such as `asciiword`, to an
  ordered list of dictionaries. The first dictionary that recognises a word
  decides what it becomes.
- `xsyn_sample.rules` is only a sample. Its lines have the form
  `word synonym1 synonym2 ...`. Write your own file in the same `tsearch_data`
  directory and point `rules` at it.
- `ts_lexize` does not depend on the table. It is the fastest way to check what
  a dictionary does with one word.
- Documents indexed before a change to the synonyms keep the old lexemes until
  you rebuild their `tsvector` values.

## Run it

```bash
pytest tests/test_extension_recipes.py -k dict_xsyn
```

## Further reading

[PostgreSQL manual: dict_xsyn](https://www.postgresql.org/docs/18/dict-xsyn.html)
<!-- --8<-- [end:body] -->
