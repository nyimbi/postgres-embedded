# src-pg-createextension
- title: PostgreSQL documentation: CREATE EXTENSION
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/sql-createextension.html
- fetched: 2026-12-18
- sha256: 5a5e4778e3be4bfe6e39d2f699e0b1f0be9efd01035de91ebdb3413da22d50b1
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"

## Passage 1
- locator: "passage starting 'Loading an extension essentially amounts' in the stored markdown"

> Loading an extension essentially amounts to running the extension's script file. The script will typically create new SQL objects such as functions, data types, operators and index support methods. `CREATE EXTENSION`

## Passage 2
- locator: "passage starting 'Installing an extension as superuser req' in the stored markdown"

> Installing an extension as superuser requires trusting that the extension's author wrote the extension installation script in a secure fashion. It is not terribly difficult for a malicious user to create trojan-horse objects that will compromise later execution of a carelessly-written extension script, allowing that user to acquire superuser privileges. However, trojan-horse objects are only hazardous if they are in the `search_path`

## Passage 3
- locator: "passage starting 'Loading an extension ordinarily requires' in the stored markdown"

> Loading an extension ordinarily requires the same privileges that would be required to create its component objects. For many extensions this means superuser privileges are needed. However, if the extension is marked *trusted* in its control file, then it can be installed by any user who has `CREATE`

## Passage 4
- locator: "passage starting 'during script execution, meaning that th' in the stored markdown"

> during script execution, meaning that they are in the extension's installation target schema or in the schema of some extension it depends on. Therefore, a good rule of thumb when dealing with extensions whose scripts have not been carefully vetted is to install them only into schemas for which CREATE privilege has not been and will not be granted to any untrusted users. Likewise for any extensions they depend on.

## Passage 5
- locator: "passage starting 'in their control files.Remember that the' in the stored markdown"

> in their control files.Remember that the extension itself is not considered to be within any schema: extensions have unqualified names that must be unique database-wide. But objects belonging to the extension can be within schemas.

## Passage 6
- locator: "passage starting 'clause, if given, applies to all extensi' in the stored markdown"

> clause, if given, applies to all extensions that get installed this way. Other options of the statement are not applied to automatically-installed extensions; in particular, their default versions are always selected.

## Passage 7
- locator: "passage starting 'privilege on the current database. In th' in the stored markdown"

> privilege on the current database. In this case the extension object itself will be owned by the calling user, but the contained objects will be owned by the bootstrap superuser (unless the extension's script explicitly assigns them to the calling user). This configuration gives the calling user the right to drop the extension, but not to modify individual objects within it.

## Passage 8
- locator: "passage starting 'The name of the extension to be installe' in the stored markdown"

> The name of the extension to be installed. PostgreSQL will create the extension using details from the file

## Passage 9
- locator: "passage starting 'The extensions supplied with PostgreSQL ' in the stored markdown"

> The extensions supplied with PostgreSQL are believed to be secure against installation-time attacks of this sort, except for a few that depend on other extensions. As stated in the documentation for those extensions, they should be installed into secure schemas, or installed into the same schemas as the extensions they depend on, or both.

## Passage 10
- locator: "passage starting 'The name of the schema in which to insta' in the stored markdown"

> The name of the schema in which to install the extension's objects, given that the extension allows its contents to be relocated. The named schema must already exist. If not specified, and the extension's control file does not specify a schema either, the current default object creation schema is used.

## Passage 11
- locator: "passage starting 'CREATE EXTENSION [ IF NOT EXISTS ][ WITH' in the stored markdown"

> CREATE EXTENSION [ IF NOT EXISTS ][ WITH ] [ SCHEMA`extension_name`

## Claim

CREATE EXTENSION loads an extension into a database, with CASCADE resolving dependencies and VERSION/UPDATE choosing the script.

## Stop

Nothing about packaging or pruning scripts.
