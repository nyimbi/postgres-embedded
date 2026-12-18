::::::::: container-fluid
:::::: {.row .justify-content-md-center}
::::: col
[![PostgreSQL Elephant Logo](/media/img/about/press/elephant.png){.logo}](/){.navbar-brand .p-0}

[]{.navbar-toggler-icon}

:::: {#pgNavbar .navbar-collapse}
- [Home](/ "Home")
- [About](/about/ "About")
- [Download](/download/ "Download")
- [Documentation](/docs/ "Documentation")
- [Community](/community/ "Community")
- [Developers](/developer/ "Developers")
- [Support](/support/ "Support")
- [Donate](/about/donate/ "Donate")
- [Your account](/account/ "Your account")

::: input-group
:::
::::
:::::
::::::

:::: {.row .justify-content-center .pg-shout-box}
::: {.col .text-white .text-center}
November 19, 2026: [PostgreSQL 19 Released!](/about/news/postgresql-19-released-3449/)
:::
::::
:::::::::

::::::::::::::::::::::::::: {.container-fluid .margin}
:::::::::::::::::::::::::: row
::::::::::::::::::::::::: {#pgContentWrap .col-11}
::::::::::::::: row
:::::::::::: {.col-md-6 .mb-2}
::::: row
:::: col
::: {}
[Documentation](/docs/ "Documentation") → [PostgreSQL 19](/docs/19/index.html)
:::
::::
:::::

:::: row
::: col
Supported Versions: [Current](/docs/current/runtime-config-error-handling.html "PostgreSQL 19 - 19.14. Error Handling"){.docs-version-selected} ([19](/docs/19/runtime-config-error-handling.html "PostgreSQL 19 - 19.14. Error Handling"){.docs-version-selected}) / [18](/docs/18/runtime-config-error-handling.html "PostgreSQL 18 - 19.14. Error Handling") / [17](/docs/17/runtime-config-error-handling.html "PostgreSQL 17 - 19.14. Error Handling") / [16](/docs/16/runtime-config-error-handling.html "PostgreSQL 16 - 19.14. Error Handling") / [15](/docs/15/runtime-config-error-handling.html "PostgreSQL 15 - 19.14. Error Handling")
:::
::::

:::: row
::: col
Development Versions: [devel](/docs/devel/runtime-config-error-handling.html "PostgreSQL devel - 19.14. Error Handling"){rel="nofollow"}
:::
::::

:::: row
::: col-12
Unsupported versions: [14](/docs/14/runtime-config-error-handling.html "PostgreSQL 14 - 19.14. Error Handling"){rel="nofollow"} / [13](/docs/13/runtime-config-error-handling.html "PostgreSQL 13 - 19.14. Error Handling"){rel="nofollow"} / [12](/docs/12/runtime-config-error-handling.html "PostgreSQL 12 - 19.14. Error Handling"){rel="nofollow"} / [11](/docs/11/runtime-config-error-handling.html "PostgreSQL 11 - 19.14. Error Handling"){rel="nofollow"} / [10](/docs/10/runtime-config-error-handling.html "PostgreSQL 10 - 19.14. Error Handling"){rel="nofollow"} / [9.6](/docs/9.6/runtime-config-error-handling.html "PostgreSQL 9.6 - 19.14. Error Handling"){rel="nofollow"} / [9.5](/docs/9.5/runtime-config-error-handling.html "PostgreSQL 9.5 - 19.14. Error Handling"){rel="nofollow"} / [9.4](/docs/9.4/runtime-config-error-handling.html "PostgreSQL 9.4 - 19.14. Error Handling"){rel="nofollow"} / [9.3](/docs/9.3/runtime-config-error-handling.html "PostgreSQL 9.3 - 19.14. Error Handling"){rel="nofollow"} / [9.2](/docs/9.2/runtime-config-error-handling.html "PostgreSQL 9.2 - 19.14. Error Handling"){rel="nofollow"} / [9.1](/docs/9.1/runtime-config-error-handling.html "PostgreSQL 9.1 - 19.14. Error Handling"){rel="nofollow"}
:::
::::
::::::::::::

:::: {.col-md-6 .col-lg-5 .offset-lg-1}
::: input-group
:::
::::
:::::::::::::::

:::::::::: {#docContent}
::: navheader
+----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| 19.14. Error Handling                                                                                                                                                                                                                                                                                                                                                |
+:===================================================================================================+:============================================================================+:================================:+==================================================================:+===========================================================================:+
| [Prev](runtime-config-compatible.html "19.13. Version and Platform Compatibility"){accesskey="p"}  | [Up](runtime-config.html "Chapter 19. Server Configuration"){accesskey="u"} | Chapter 19. Server Configuration | [Home](index.html "PostgreSQL 19.0 Documentation"){accesskey="h"} |  [Next](runtime-config-preset.html "19.15. Preset Options"){accesskey="n"} |
+----------------------------------------------------------------------------------------------------+-----------------------------------------------------------------------------+----------------------------------+-------------------------------------------------------------------+----------------------------------------------------------------------------+

------------------------------------------------------------------------
:::

::::::: {#RUNTIME-CONFIG-ERROR-HANDLING .sect1}
::::: titlepage
:::: {}
::: {}
## 19.14. Error Handling [\#](#RUNTIME-CONFIG-ERROR-HANDLING){.id_link} {#error-handling .title style="clear: both"}
:::
::::
:::::

::: variablelist

[`exit_on_error`{.varname} (`boolean`{.type}) []{#id-1.6.6.17.2.1.1.3 .indexterm}]{.term} [\#](#GUC-EXIT-ON-ERROR){.id_link}

: If on, any error will terminate the current session. By default, this is set to off, so that only FATAL errors will terminate the session.

[`restart_after_crash`{.varname} (`boolean`{.type}) []{#id-1.6.6.17.2.2.1.3 .indexterm}]{.term} [\#](#GUC-RESTART-AFTER-CRASH){.id_link}

: When set to on, which is the default, [PostgreSQL]{.productname} will automatically reinitialize after a backend crash. Leaving this value set to on is normally the best way to maximize the availability of the database. However, in some circumstances, such as when [PostgreSQL]{.productname} is being invoked by clusterware, it may be useful to disable the restart so that the clusterware can gain control and take any actions it deems appropriate.

  This parameter can only be set in the `postgresql.conf`{.filename} file or on the server command line.

[`data_sync_retry`{.varname} (`boolean`{.type}) []{#id-1.6.6.17.2.3.1.3 .indexterm}]{.term} [\#](#GUC-DATA-SYNC-RETRY){.id_link}

: When set to off, which is the default, [PostgreSQL]{.productname} will raise a PANIC-level error on failure to flush modified data files to the file system. This causes the database server to crash. This parameter can only be set at server start.

  On some operating systems, the status of data in the kernel\'s page cache is unknown after a write-back failure. In some cases it might have been entirely forgotten, making it unsafe to retry; the second attempt may be reported as successful, when in fact the data has been lost. In these circumstances, the only way to avoid data loss is to recover from the WAL after any failure is reported, preferably after investigating the root cause of the failure and replacing any faulty hardware.

  If set to on, [PostgreSQL]{.productname} will instead report an error but continue to run so that the data flushing operation can be retried in a later checkpoint. Only set it to on after investigating the operating system\'s treatment of buffered data in case of write-back failure.

[`recovery_init_sync_method`{.varname} (`enum`{.type}) []{#id-1.6.6.17.2.4.1.3 .indexterm}]{.term} [\#](#GUC-RECOVERY-INIT-SYNC-METHOD){.id_link}

: When set to `fsync`{.literal}, which is the default, [PostgreSQL]{.productname} will recursively open and synchronize all files in the data directory before crash recovery begins. The search for files will follow symbolic links for the WAL directory and each configured tablespace (but not any other symbolic links). This is intended to make sure that all WAL and data files are durably stored on disk before replaying changes. This applies whenever starting a database cluster that did not shut down cleanly, including copies created with [pg_basebackup]{.application}.

  On Linux, `syncfs`{.literal} may be used instead, to ask the operating system to synchronize the file systems that contain the data directory, the WAL files and each tablespace (but not any other file systems that may be reachable through symbolic links). This may be a lot faster than the `fsync`{.literal} setting, because it doesn\'t need to open each file one by one. On the other hand, it may be slower if a file system is shared by other applications that modify a lot of files, since those files will also be written to disk. Furthermore, on versions of Linux before 5.8, I/O errors encountered while writing data to disk may not be reported to [PostgreSQL]{.productname}, and relevant error messages may appear only in kernel logs.

  This parameter can only be set in the `postgresql.conf`{.filename} file or on the server command line.
:::
:::::::

::: navfooter

------------------------------------------------------------------------

  ---------------------------------------------------------------------------------------------------- ----------------------------------------------------------------------------- ----------------------------------------------------------------------------
  [Prev](runtime-config-compatible.html "19.13. Version and Platform Compatibility"){accesskey="p"}     [Up](runtime-config.html "Chapter 19. Server Configuration"){accesskey="u"}     [Next](runtime-config-preset.html "19.15. Preset Options"){accesskey="n"}
  19.13. Version and Platform Compatibility                                                                  [Home](index.html "PostgreSQL 19.0 Documentation"){accesskey="h"}                                                              19.15. Preset Options
  ---------------------------------------------------------------------------------------------------- ----------------------------------------------------------------------------- ----------------------------------------------------------------------------
:::
::::::::::

::: {#docComments}
## Submit correction

If you see anything in the documentation that is not correct, does not match your experience with the particular feature or requires further clarification, please use [this form](/account/comments/new/19/runtime-config-error-handling.html/){rel="nofollow"} to report a documentation issue.
:::
:::::::::::::::::::::::::
::::::::::::::::::::::::::
:::::::::::::::::::::::::::

::: container
[Policies](/about/policies/) \| [Code of Conduct](/about/policies/coc/) \| [About PostgreSQL](/about/) \| [Contact](/about/contact/)\

Copyright © 1996-2026 The PostgreSQL Global Development Group
:::
