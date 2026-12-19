:::: header
::: navheader
+--------------------------------------------------------------------------------------------------------------------------+
| ST_IsValid                                                                                                               |
+:==============================================+:========================:+==============================================:+
| [Prev](ST_SwapOrdinates.html){accesskey="p"}  | 7.6. Geometry Validation |  [Next](ST_IsValidDetail.html){accesskey="n"} |
+-----------------------------------------------+--------------------------+-----------------------------------------------+
:::
::::

:::::::::::::::::::::::: {#ST_IsValid .refentry}
::: titlepage
:::

::: refnamediv
## Name

ST_IsValid --- Tests if a geometry is well-formed in 2D.
:::

:::: refsynopsisdiv
## Synopsis

::: funcsynopsis
`boolean `{.funcdef}**`ST_IsValid`{.funcdef}**`(`{.funcdef}geometry `g`{.variable .pdparam}`)`;

`boolean `{.funcdef}**`ST_IsValid`{.funcdef}**`(`{.funcdef}geometry `g`{.variable .pdparam}, integer `flags`{.variable .pdparam}`)`;
:::
::::

::::: {#id9738 .refsection}
## Description

Tests if an ST_Geometry value is well-formed and valid in 2D according to the OGC rules. For geometries with 3 and 4 dimensions, the validity is still only tested in 2 dimensions. For geometries that are invalid, a PostgreSQL NOTICE is emitted providing details of why it is not valid.

For the version with the `flags`{.varname} parameter, supported values are documented in [ST_IsValidDetail](ST_IsValidDetail.html "ST_IsValidDetail"){.xref} This version does not print a NOTICE explaining invalidity.

For more information on the definition of geometry validity, refer to [Section 4.4, "Geometry Validation"](using_postgis_dbmanagement.html#OGC_Validity "4.4. Geometry Validation"){.xref}

::: note
+:-------------------------------:+:-----------------------------------------------------------------------------------+
| ![\[Note\]](../images/note.png) |                                                                                    |
|                                 +------------------------------------------------------------------------------------+
|                                 | SQL-MM defines the result of ST_IsValid(NULL) to be 0, while PostGIS returns NULL. |
+---------------------------------+------------------------------------------------------------------------------------+
:::

Performed by the GEOS module.

The version accepting flags is available starting with 2.0.0.

[![](../images/check.png)]{.inlinemediaobject} This method implements the [OGC Simple Features Implementation Specification for SQL 1.1.](http://www.opengeospatial.org/standards/sfs){.link target="_top"}

[![](../images/check.png)]{.inlinemediaobject} This method implements the SQL/MM specification. SQL-MM 3: 5.1.9

::: note
+:-------------------------------:+:-------------------------------------------------------------------------------------------------------------------+
| ![\[Note\]](../images/note.png) |                                                                                                                    |
|                                 +--------------------------------------------------------------------------------------------------------------------+
|                                 | Neither OGC-SFS nor SQL-MM specifications include a flag argument for ST_IsValid. The flag is a PostGIS extension. |
+---------------------------------+--------------------------------------------------------------------------------------------------------------------+
:::
:::::

::::::::::::::: {#id9761 .refsection}
## Examples

::::: {.postgis-example-block .postgis-example-code .postgis-example-language-sql role="group" postgis-block="code" postgis-visual-id="visual-st-isvalid-01" postgis-language="sql" aria-labelledby="postgis-block-label-id9763"}
:::: postgis-example-header
::: {#postgis-block-label-id9763 .postgis-example-label}
Code
:::

Copy
::::

SELECT ST_IsValid(\'LINESTRING(0 0,1 1)\') As good_line,\
ST_IsValid(\'POLYGON((0 0,1 1,1 2,1 1,0 0))\') As bad_poly;
:::::

::::: {.postgis-example-block .postgis-example-output role="group" postgis-block="output" postgis-visual-id="visual-st-isvalid-01" postgis-show-text-label="Show text" postgis-hide-text-label="Hide text" postgis-show-output-text-label="Show output text" postgis-hide-output-text-label="Hide output text" postgis-show-hexewkb-label="Show HEXEWKB" postgis-show-native-hexewkb-label="Show native HEXEWKB" postgis-show-ewkt-label="Show EWKT" postgis-show-readable-ewkt-label="Show readable EWKT" aria-labelledby="postgis-block-label-id9764"}
:::: postgis-example-header
::: {#postgis-block-label-id9764 .postgis-example-label}
Output
:::
::::

NOTICE:  Self-intersection at or near point 0 0\
 good_line \| bad_poly\
\-\-\-\-\-\-\-\-\-\--+\-\-\-\-\-\-\-\-\--\
 t         \| f
:::::

::::: {.postgis-geometry-figure postgis-built-geometry="true" postgis-visual-id="visual-st-isvalid-01"}
:::: postgis-example-header
::: postgis-example-label
Figure
:::
::::

![Geometry figure for visual-st-isvalid-01](../images/visual-examples/visual-st-isvalid-01.svg?v=3353941095){.postgis-geometry-figure-fallback}
:::::

Find tables with invalid geometries in registered geometry columns.

::::: {.postgis-example-block .postgis-example-code .postgis-example-language-sql role="group" postgis-block="code" postgis-language="sql" aria-labelledby="postgis-block-label-id9766"}
:::: postgis-example-header
::: {#postgis-block-label-id9766 .postgis-example-label}
Code
:::

Copy
::::

\
CREATE TEMP TABLE invalid_geometry_columns (\
    table_name text,\
    column_name text,\
    invalid_count bigint\
);\
\
DO \$\$\
DECLARE\
    rec record;\
    invalid_count bigint;\
BEGIN\
    FOR rec IN\
        SELECT f_table_schema, f_table_name, f_geometry_column\
        FROM geometry_columns\
        ORDER BY f_table_schema, f_table_name, f_geometry_column\
    LOOP\
        EXECUTE format(\
            \'SELECT count(\*) FROM %I.%I WHERE NOT ST_IsValid(%I, 0)\',\
            rec.f_table_schema,\
            rec.f_table_name,\
            rec.f_geometry_column\
        ) INTO invalid_count;\
\
        IF invalid_count \> 0 THEN\
            INSERT INTO invalid_geometry_columns\
            VALUES (\
                format(\'%I.%I\', rec.f_table_schema, rec.f_table_name),\
                rec.f_geometry_column,\
                invalid_count\
            );\
        END IF;\
    END LOOP;\
END;\
\$\$;\
\
SELECT \* FROM invalid_geometry_columns;\
:::::
:::::::::::::::

::: {#id9767 .refsection}
## See Also

[ST_IsSimple](ST_IsSimple.html "ST_IsSimple"){.xref}, [ST_IsValidReason](ST_IsValidReason.html "ST_IsValidReason"){.xref}, [ST_IsValidDetail](ST_IsValidDetail.html "ST_IsValidDetail"){.xref},
:::
::::::::::::::::::::::::

::: navfooter
  ----------------------------------------------- --------------------------------------------------------- -----------------------------------------------
  [Prev](ST_SwapOrdinates.html){accesskey="p"}     [Up](reference.html#Geometry_Validation){accesskey="u"}     [Next](ST_IsValidDetail.html){accesskey="n"}
  ST_SwapOrdinates                                            [Home](index.html){accesskey="h"}                                            ST_IsValidDetail
  ----------------------------------------------- --------------------------------------------------------- -----------------------------------------------
:::
