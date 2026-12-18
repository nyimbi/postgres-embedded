ALTER EXTENSION — change the definition of an extension

ALTER EXTENSIONUPDATE [ TO`name`

] ALTER EXTENSION`new_version`

SET SCHEMA`name`

ALTER EXTENSION`new_schema`

ADD`name`

ALTER EXTENSION`member_object`

DROP`name`

where`member_object`

is: ACCESS METHOD`member_object`

| AGGREGATE`object_name`

(`aggregate_name`

) | CAST (`aggregate_signature`

AS`source_type`

) | COLLATION`target_type`

| CONVERSION`object_name`

| DOMAIN`object_name`

| EVENT TRIGGER`object_name`

| FOREIGN DATA WRAPPER`object_name`

| FOREIGN TABLE`object_name`

| FUNCTION`object_name`

[ ( [ [`function_name`

] [`argmode`

]`argname`

[, ...] ] ) ] | MATERIALIZED VIEW`argtype`

| OPERATOR`object_name`

(`operator_name`

,`left_type`

) | OPERATOR CLASS`right_type`

USING`object_name`

| OPERATOR FAMILY`index_method`

USING`object_name`

| [ PROCEDURAL ] LANGUAGE`index_method`

| PROCEDURE`object_name`

[ ( [ [`procedure_name`

] [`argmode`

]`argname`

[, ...] ] ) ] | ROUTINE`argtype`

[ ( [ [`routine_name`

] [`argmode`

]`argname`

[, ...] ] ) ] | SCHEMA`argtype`

| SEQUENCE`object_name`

| SERVER`object_name`

| TABLE`object_name`

| TEXT SEARCH CONFIGURATION`object_name`

| TEXT SEARCH DICTIONARY`object_name`

| TEXT SEARCH PARSER`object_name`

| TEXT SEARCH TEMPLATE`object_name`

| TRANSFORM FOR`object_name`

LANGUAGE`type_name`

| TYPE`lang_name`

| VIEW`object_name`

and`object_name`

is: * | [`aggregate_signature`

] [`argmode`

]`argname`

[ , ... ] | [ [`argtype`

] [`argmode`

]`argname`

[ , ... ] ] ORDER BY [`argtype`

] [`argmode`

]`argname`

[ , ... ]`argtype`


`ALTER EXTENSION`

changes the definition of an installed extension. There are several subforms:

`UPDATE`

This form updates the extension to a newer version. The extension must supply a suitable update script (or series of scripts) that can modify the currently-installed version into the requested version.

`SET SCHEMA`

This form moves the extension's objects into another schema. The extension has to be *relocatable* for this command to succeed.

`ADD ``member_object`


This form adds an existing object to the extension. This is mainly useful in extension update scripts. The object will subsequently be treated as a member of the extension; notably, it can only be dropped by dropping the extension.

`DROP ``member_object`


This form removes a member object from the extension. This is mainly useful in extension update scripts. The object is not dropped, only disassociated from the extension.

See Section 36.17 for more information about these operations.

You must own the extension to use `ALTER EXTENSION`

. The `ADD`

/`DROP`

forms require ownership of the added/dropped object as well.

`name`

The name of an installed extension.

`new_version`

The desired new version of the extension. This can be written as either an identifier or a string literal. If not specified, `ALTER EXTENSION UPDATE`

attempts to update to whatever is shown as the default version in the extension's control file.

`new_schema`

The new schema for the extension.

`object_name`

`aggregate_name`

`function_name`

`operator_name`

`procedure_name`

`routine_name`

The name of an object to be added to or removed from the extension. Names of tables, aggregates, domains, foreign tables, functions, operators, operator classes, operator families, procedures, routines, sequences, text search objects, types, and views can be schema-qualified.

`source_type`

The name of the source data type of the cast.

`target_type`

The name of the target data type of the cast.

`argmode`

The mode of a function, procedure, or aggregate argument: `IN`

, `OUT`

, `INOUT`

, or `VARIADIC`

. If omitted, the default is `IN`

. Note that `ALTER EXTENSION`

does not actually pay any attention to `OUT`

arguments, since only the input arguments are needed to determine the function's identity. So it is sufficient to list the `IN`

, `INOUT`

, and `VARIADIC`

arguments.

`argname`

The name of a function, procedure, or aggregate argument. Note that `ALTER EXTENSION`

does not actually pay any attention to argument names, since only the argument data types are needed to determine the function's identity.

`argtype`

The data type of a function, procedure, or aggregate argument.

`left_type`

`right_type`

The data type(s) of the operator's arguments (optionally schema-qualified). Write `NONE`

for the missing argument of a prefix operator.

`PROCEDURAL`

This is a noise word.

`type_name`

The name of the data type of the transform.

`lang_name`

The name of the language of the transform.

To update the `hstore`

extension to version 2.0:

ALTER EXTENSION hstore UPDATE TO '2.0';

To change the schema of the `hstore`

extension to `utils`

:

ALTER EXTENSION hstore SET SCHEMA utils;

To add an existing function to the `hstore`

extension:

ALTER EXTENSION hstore ADD FUNCTION populate_record(anyelement, hstore);

`ALTER EXTENSION`

is a PostgreSQL extension.

If you see anything in the documentation that is not correct, does not match your experience with the particular feature or requires further clarification, please use this form to report a documentation issue.