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

:::::::::::::::::::::::::::::::::::::::::::::::::::: {.container-fluid .margin}
::::::::::::::::::::::::::::::::::::::::::::::::::: row
:::::::::::::::::::::::::::::::::::::::::::::::::: {#pgContentWrap .col-11}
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
Supported Versions: [Current](/docs/current/app-pg-ctl.html "PostgreSQL 19 - pg_ctl"){.docs-version-selected} ([19](/docs/19/app-pg-ctl.html "PostgreSQL 19 - pg_ctl"){.docs-version-selected}) / [18](/docs/18/app-pg-ctl.html "PostgreSQL 18 - pg_ctl") / [17](/docs/17/app-pg-ctl.html "PostgreSQL 17 - pg_ctl") / [16](/docs/16/app-pg-ctl.html "PostgreSQL 16 - pg_ctl") / [15](/docs/15/app-pg-ctl.html "PostgreSQL 15 - pg_ctl")
:::
::::

:::: row
::: col
Development Versions: [devel](/docs/devel/app-pg-ctl.html "PostgreSQL devel - pg_ctl"){rel="nofollow"}
:::
::::

:::: row
::: col-12
Unsupported versions: [14](/docs/14/app-pg-ctl.html "PostgreSQL 14 - pg_ctl"){rel="nofollow"} / [13](/docs/13/app-pg-ctl.html "PostgreSQL 13 - pg_ctl"){rel="nofollow"} / [12](/docs/12/app-pg-ctl.html "PostgreSQL 12 - pg_ctl"){rel="nofollow"} / [11](/docs/11/app-pg-ctl.html "PostgreSQL 11 - pg_ctl"){rel="nofollow"} / [10](/docs/10/app-pg-ctl.html "PostgreSQL 10 - pg_ctl"){rel="nofollow"} / [9.6](/docs/9.6/app-pg-ctl.html "PostgreSQL 9.6 - pg_ctl"){rel="nofollow"} / [9.5](/docs/9.5/app-pg-ctl.html "PostgreSQL 9.5 - pg_ctl"){rel="nofollow"} / [9.4](/docs/9.4/app-pg-ctl.html "PostgreSQL 9.4 - pg_ctl"){rel="nofollow"} / [9.3](/docs/9.3/app-pg-ctl.html "PostgreSQL 9.3 - pg_ctl"){rel="nofollow"} / [9.2](/docs/9.2/app-pg-ctl.html "PostgreSQL 9.2 - pg_ctl"){rel="nofollow"} / [9.1](/docs/9.1/app-pg-ctl.html "PostgreSQL 9.1 - pg_ctl"){rel="nofollow"} / [9.0](/docs/9.0/app-pg-ctl.html "PostgreSQL 9.0 - pg_ctl"){rel="nofollow"} / [8.4](/docs/8.4/app-pg-ctl.html "PostgreSQL 8.4 - pg_ctl"){rel="nofollow"} / [8.3](/docs/8.3/app-pg-ctl.html "PostgreSQL 8.3 - pg_ctl"){rel="nofollow"} / [8.2](/docs/8.2/app-pg-ctl.html "PostgreSQL 8.2 - pg_ctl"){rel="nofollow"} / [8.1](/docs/8.1/app-pg-ctl.html "PostgreSQL 8.1 - pg_ctl"){rel="nofollow"} / [8.0](/docs/8.0/app-pg-ctl.html "PostgreSQL 8.0 - pg_ctl"){rel="nofollow"} / [7.4](/docs/7.4/app-pg-ctl.html "PostgreSQL 7.4 - pg_ctl"){rel="nofollow"} / [7.3](/docs/7.3/app-pg-ctl.html "PostgreSQL 7.3 - pg_ctl"){rel="nofollow"} / [7.2](/docs/7.2/app-pg-ctl.html "PostgreSQL 7.2 - pg_ctl"){rel="nofollow"} / [7.1](/docs/7.1/app-pg-ctl.html "PostgreSQL 7.1 - pg_ctl"){rel="nofollow"}
:::
::::
::::::::::::

:::: {.col-md-6 .col-lg-5 .offset-lg-1}
::: input-group
:::
::::
:::::::::::::::

::::::::::::::::::::::::::::::::::: {#docContent}
::: navheader
+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| [pg_ctl]{.application}                                                                                                                                                                                                                                                                                                   |
+:==========================================================================+:============================================================================+:==============================:+==================================================================:+==========================================================:+
| [Prev](app-pgcreatesubscriber.html "pg_createsubscriber"){accesskey="p"}  | [Up](reference-server.html "PostgreSQL Server Applications"){accesskey="u"} | PostgreSQL Server Applications | [Home](index.html "PostgreSQL 19.0 Documentation"){accesskey="h"} |  [Next](app-pgresetwal.html "pg_resetwal"){accesskey="n"} |
+---------------------------------------------------------------------------+-----------------------------------------------------------------------------+--------------------------------+-------------------------------------------------------------------+-----------------------------------------------------------+

------------------------------------------------------------------------
:::

:::::::::::::::::::::::::::::::: {#APP-PG-CTL .refentry}
::: titlepage
:::

[]{#id-1.9.5.8.1 .indexterm}

::: refnamediv
## [[pg_ctl]{.application}]{.refentrytitle}

pg_ctl --- initialize, start, stop, or control a [PostgreSQL]{.productname} server
:::

:::::::::::::: refsynopsisdiv
## Synopsis

::: cmdsynopsis
`pg_ctl`{.command} `init[db]`{.option} \[`-D`{.option} *`datadir`*\] \[`-s`{.option}\] \[`-o`{.option} *`initdb-options`*\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `start`{.option} \[`-D`{.option} *`datadir`*\] \[`-l`{.option} *`filename`*\] \[`-W`{.option}\] \[`-t`{.option} *`seconds`*\] \[`-s`{.option}\] \[`-o`{.option} *`options`*\] \[`-p`{.option} *`path`*\] \[`-c`{.option}\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `stop`{.option} \[`-D`{.option} *`datadir`*\] \[`-m`{.option} `s[mart]`{.option} \| `f[ast]`{.option} \| `i[mmediate]`{.option} \] \[`-W`{.option}\] \[`-t`{.option} *`seconds`*\] \[`-s`{.option}\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `restart`{.option} \[`-D`{.option} *`datadir`*\] \[`-m`{.option} `s[mart]`{.option} \| `f[ast]`{.option} \| `i[mmediate]`{.option} \] \[`-W`{.option}\] \[`-t`{.option} *`seconds`*\] \[`-s`{.option}\] \[`-o`{.option} *`options`*\] \[`-c`{.option}\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `reload`{.option} \[`-D`{.option} *`datadir`*\] \[`-s`{.option}\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `status`{.option} \[`-D`{.option} *`datadir`*\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `promote`{.option} \[`-D`{.option} *`datadir`*\] \[`-W`{.option}\] \[`-t`{.option} *`seconds`*\] \[`-s`{.option}\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `logrotate`{.option} \[`-D`{.option} *`datadir`*\] \[`-s`{.option}\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `kill`{.option} *`signal_name`* *`process_id`*
:::

On Microsoft Windows, also:

::: cmdsynopsis
`pg_ctl`{.command} `register`{.option} \[`-D`{.option} *`datadir`*\] \[`-N`{.option} *`servicename`*\] \[`-U`{.option} *`username`*\] \[`-P`{.option} *`password`*\] \[`-S`{.option} `a[uto]`{.option} \| `d[emand]`{.option} \] \[`-e`{.option} *`source`*\] \[`-W`{.option}\] \[`-t`{.option} *`seconds`*\] \[`-s`{.option}\] \[`-o`{.option} *`options`*\]
:::

::: cmdsynopsis
`pg_ctl`{.command} `unregister`{.option} \[`-N`{.option} *`servicename`*\]
:::
::::::::::::::

::: {#APP-PG-CTL-DESCRIPTION .refsect1}
## Description

[pg_ctl]{.application} is a utility for initializing a [PostgreSQL]{.productname} database cluster, starting, stopping, or restarting the [PostgreSQL]{.productname} database server ([[[postgres]{.application}]{.refentrytitle}](app-postgres.html "postgres"){.xref}), or displaying the status of a running server. Although the server can be started manually, [pg_ctl]{.application} encapsulates tasks such as redirecting log output and properly detaching from the terminal and process group. It also provides convenient options for controlled shutdown.

The `init`{.option} or `initdb`{.option} mode creates a new [PostgreSQL]{.productname} database cluster, that is, a collection of databases that will be managed by a single server instance. This mode invokes the `initdb`{.command} command. See [[[initdb]{.application}]{.refentrytitle}](app-initdb.html "initdb"){.xref} for details.

`start`{.option} mode launches a new server. The server is started in the background, and its standard input is attached to `/dev/null`{.filename} (or `nul`{.literal} on Windows). On Unix-like systems, by default, the server\'s standard output and standard error are sent to [pg_ctl]{.application}\'s standard output (not standard error). The standard output of [pg_ctl]{.application} should then be redirected to a file or piped to another process such as a log rotating program like [rotatelogs]{.application}; otherwise `postgres`{.command} will write its output to the controlling terminal (from the background) and will not leave the shell\'s process group. On Windows, by default the server\'s standard output and standard error are sent to the terminal. These default behaviors can be changed by using `-l`{.option} to append the server\'s output to a log file. Use of either `-l`{.option} or output redirection is recommended.

`stop`{.option} mode shuts down the server that is running in the specified data directory. Three different shutdown methods can be selected with the `-m`{.option} option. ["[Smart]{.quote}"]{.quote} mode disallows new connections, then waits for all existing clients to disconnect. If the server is in hot standby, recovery and streaming replication will be terminated once all clients have disconnected. ["[Fast]{.quote}"]{.quote} mode (the default) does not wait for clients to disconnect. All active transactions are rolled back and clients are forcibly disconnected, then the server is shut down. ["[Immediate]{.quote}"]{.quote} mode will abort all server processes immediately, without a clean shutdown. This choice will lead to a crash-recovery cycle during the next server start.

`restart`{.option} mode effectively executes a stop followed by a start. This allows changing the `postgres`{.command} command-line options, or changing configuration-file options that cannot be changed without restarting the server. If relative paths were used on the command line during server start, `restart`{.option} might fail unless [pg_ctl]{.application} is executed in the same current directory as it was during server start.

`reload`{.option} mode simply sends the `postgres`{.command} server process a [SIGHUP]{.systemitem} signal, causing it to reread its configuration files (`postgresql.conf`{.filename}, `pg_hba.conf`{.filename}, etc.). This allows changing configuration-file options that do not require a full server restart to take effect.

`status`{.option} mode checks whether a server is running in the specified data directory. If it is, the server\'s PID and the command line options that were used to invoke it are displayed. If the server is not running, [pg_ctl]{.application} returns an exit status of 3. If an accessible data directory is not specified, [pg_ctl]{.application} returns an exit status of 4.

`promote`{.option} mode commands the standby server that is running in the specified data directory to end standby mode and begin read-write operations.

`logrotate`{.option} mode rotates the server log file. For details on how to use this mode with external log rotation tools, see [Section 24.3](logfile-maintenance.html "24.3. Log File Maintenance"){.xref}.

`kill`{.option} mode sends a signal to a specified process. This is primarily valuable on [Microsoft Windows]{.productname} which does not have a built-in [kill]{.application} command. Use `--help`{.literal} to see a list of supported signal names.

`register`{.option} mode registers the [PostgreSQL]{.productname} server as a system service on [Microsoft Windows]{.productname}. The `-S`{.option} option allows selection of service start type, either ["[auto]{.quote}"]{.quote} (start service automatically on system startup) or ["[demand]{.quote}"]{.quote} (start service on demand).

`unregister`{.option} mode unregisters a system service on [Microsoft Windows]{.productname}. This undoes the effects of the `register`{.option} command.
:::

:::::: {#APP-PG-CTL-OPTIONS .refsect1}
## Options

::: variablelist

[`-c`{.option}\
]{.term}[`--core-files`{.option}]{.term}

: Attempt to allow server crashes to produce core files, on platforms where this is possible, by lifting any soft resource limit placed on core files. This is useful in debugging or diagnosing problems by allowing a stack trace to be obtained from a failed server process.

[`-D `{.option}*`datadir`*\
]{.term}[`--pgdata=`{.option}*`datadir`*]{.term}

: Specifies the file system location of the database configuration files. If this option is omitted, the environment variable `PGDATA`{.envar} is used.

[`-l `{.option}*`filename`*\
]{.term}[`--log=`{.option}*`filename`*]{.term}

: Append the server log output to *`filename`*. If the file does not exist, it is created. By default, only the cluster owner can access the log file. If group access is enabled in the cluster, users in the same group as the cluster owner can also read it.

[`-m `{.option}*`mode`*\
]{.term}[`--mode=`{.option}*`mode`*]{.term}

: Specifies the shutdown mode. *`mode`* can be `smart`{.literal}, `fast`{.literal}, or `immediate`{.literal}, or the first letter of one of these three. If this option is omitted, `fast`{.literal} is the default.

[`-o `{.option}*`options`*\
]{.term}[`--options=`{.option}*`options`*]{.term}

: Specifies options to be passed directly to the `postgres`{.command} command. `-o`{.option} can be specified multiple times, with all the given options being passed through.

  The *`options`* should usually be surrounded by single or double quotes to ensure that they are passed through as a group.

[`-o `{.option}*`initdb-options`*\
]{.term}[`--options=`{.option}*`initdb-options`*]{.term}

: Specifies options to be passed directly to the `initdb`{.command} command. `-o`{.option} can be specified multiple times, with all the given options being passed through.

  The *`initdb-options`* should usually be surrounded by single or double quotes to ensure that they are passed through as a group.

[`-p `{.option}*`path`*]{.term}

: Specifies the location of the `postgres`{.filename} executable. By default the `postgres`{.filename} executable is taken from the same directory as `pg_ctl`{.command}, or failing that, the hard-wired installation directory. It is not necessary to use this option unless you are doing something unusual and get errors that the `postgres`{.filename} executable was not found.

  In `init`{.literal} mode, this option analogously specifies the location of the `initdb`{.filename} executable.

[`-s`{.option}\
]{.term}[`--silent`{.option}]{.term}

: Print only errors, no informational messages.

[`-t `{.option}*`seconds`*\
]{.term}[`--timeout=`{.option}*`seconds`*]{.term}

: Specifies the maximum number of seconds to wait when waiting for an operation to complete (see option `-w`{.option}). Defaults to the value of the `PGCTLTIMEOUT`{.envar} environment variable or, if not set, to 60 seconds.

[`-V`{.option}\
]{.term}[`--version`{.option}]{.term}

: Print the [pg_ctl]{.application} version and exit.

[`-w`{.option}\
]{.term}[`--wait`{.option}]{.term}

: Wait for the operation to complete. This is supported for the modes `start`{.literal}, `stop`{.literal}, `restart`{.literal}, `promote`{.literal}, and `register`{.literal}, and is the default for those modes.

  When waiting, `pg_ctl`{.command} repeatedly checks the server\'s PID file, sleeping for a short amount of time between checks. Startup is considered complete when the PID file indicates that the server is ready to accept connections. Shutdown is considered complete when the server removes the PID file. `pg_ctl`{.command} returns an exit code based on the success of the startup or shutdown.

  If the operation does not complete within the timeout (see option `-t`{.option}), then `pg_ctl`{.command} exits with a nonzero exit status. But note that the operation might continue in the background and eventually succeed.

[`-W`{.option}\
]{.term}[`--no-wait`{.option}]{.term}

: Do not wait for the operation to complete. This is the opposite of the option `-w`{.option}.

  If waiting is disabled, the requested action is triggered, but there is no feedback about its success. In that case, the server log file or an external monitoring system would have to be used to check the progress and success of the operation.

  In prior releases of PostgreSQL, this was the default except for the `stop`{.literal} mode.

[`-?`{.option}\
]{.term}[`--help`{.option}]{.term}

: Show help about [pg_ctl]{.application} command line arguments, and exit.
:::

If an option is specified that is valid, but not relevant to the selected operating mode, [pg_ctl]{.application} ignores it.

:::: {#APP-PG-CTL-WINDOWS-OPTIONS .refsect2}
### Options for Windows

::: variablelist

[`-e `{.option}*`source`*]{.term}

: Name of the event source for [pg_ctl]{.application} to use for logging to the event log when running as a Windows service. The default is `PostgreSQL`{.literal}. Note that this only controls messages sent from [pg_ctl]{.application} itself; once started, the server will use the event source specified by its [event_source](runtime-config-logging.html#GUC-EVENT-SOURCE){.xref} parameter. Should the server fail very early in startup, before that parameter has been set, it might also log using the default event source name `PostgreSQL`{.literal}.

[`-N `{.option}*`servicename`*]{.term}

: Name of the system service to register. This name will be used as both the service name and the display name. The default is `PostgreSQL`{.literal}.

[`-P `{.option}*`password`*]{.term}

: Password for the user to run the service as.

[`-S `{.option}*`start-type`*]{.term}

: Start type of the system service. *`start-type`* can be `auto`{.literal}, or `demand`{.literal}, or the first letter of one of these two. If this option is omitted, `auto`{.literal} is the default.

[`-U `{.option}*`username`*]{.term}

: User name for the user to run the service as. For domain users, use the format `DOMAIN\username`{.literal}.
:::
::::
::::::

:::: {#id-1.9.5.8.7 .refsect1}
## Environment

::: variablelist

[`PGCTLTIMEOUT`{.envar}]{.term}

: Default limit on the number of seconds to wait when waiting for startup or shutdown to complete. If not set, the default is 60 seconds.

[`PGDATA`{.envar}]{.term}

: Default data directory location.
:::

Most `pg_ctl`{.command} modes require knowing the data directory location; therefore, the `-D`{.option} option is required unless `PGDATA`{.envar} is set.

For additional variables that affect the server, see [[[postgres]{.application}]{.refentrytitle}](app-postgres.html "postgres"){.xref}.
::::

:::: {#id-1.9.5.8.8 .refsect1}
## Files

::: variablelist

[`postmaster.pid`{.filename}]{.term}

: [pg_ctl]{.application} examines this file in the data directory to determine whether the server is currently running.

[`postmaster.opts`{.filename}]{.term}

: If this file exists in the data directory, [pg_ctl]{.application} (in `restart`{.option} mode) will pass the contents of the file as options to [postgres]{.application}, unless overridden by the `-o`{.option} option. The contents of this file are also displayed in `status`{.option} mode.
:::
::::

::::::: {#R1-APP-PGCTL-2 .refsect1}
## Examples

::: {#R2-APP-PGCTL-3 .refsect2}
### Starting the Server

To start the server, waiting until the server is accepting connections:

\
`$`{.prompt} **`pg_ctl start`**\

To start the server using port 5433, and running without `fsync`{.function}, use:

\
`$`{.prompt} **`pg_ctl -o "-F -p 5433" start`**\
:::

::: {#R2-APP-PGCTL-4 .refsect2}
### Stopping the Server

To stop the server, use:

\
`$`{.prompt} **`pg_ctl stop`**\

The `-m`{.option} option allows control over [*how*]{.emphasis} the server shuts down:

\
`$`{.prompt} **`pg_ctl stop -m smart`**\
:::

::: {#R2-APP-PGCTL-5 .refsect2}
### Restarting the Server

Restarting the server is almost equivalent to stopping the server and starting it again, except that by default, `pg_ctl`{.command} saves and reuses the command line options that were passed to the previously-running instance. To restart the server using the same options as before, use:

\
`$`{.prompt} **`pg_ctl restart`**\

But if `-o`{.option} is specified, that replaces any previous options. To restart using port 5433, disabling `fsync`{.function} upon restart:

\
`$`{.prompt} **`pg_ctl -o "-F -p 5433" restart`**\
:::

::: {#R2-APP-PGCTL-6 .refsect2}
### Showing the Server Status

Here is sample status output from [pg_ctl]{.application}:

\
`$`{.prompt} **`pg_ctl status`**\
\
`pg_ctl: server is running (PID: 13718)`{.computeroutput}\
`/usr/local/pgsql/bin/postgres "-D" "/usr/local/pgsql/data" "-p" "5433" "-B" "128"`{.computeroutput}\

The second line is the command that would be invoked in restart mode.
:::
:::::::

::: {#id-1.9.5.8.10 .refsect1}
## See Also

[[[[initdb]{.application}]{.refentrytitle}](app-initdb.html "initdb"){.xref}, [[[postgres]{.application}]{.refentrytitle}](app-postgres.html "postgres"){.xref}]{.simplelist}
:::
::::::::::::::::::::::::::::::::

::: navfooter

------------------------------------------------------------------------

  --------------------------------------------------------------------------- ----------------------------------------------------------------------------- -----------------------------------------------------------
  [Prev](app-pgcreatesubscriber.html "pg_createsubscriber"){accesskey="p"}     [Up](reference-server.html "PostgreSQL Server Applications"){accesskey="u"}     [Next](app-pgresetwal.html "pg_resetwal"){accesskey="n"}
  [pg_createsubscriber]{.application}                                               [Home](index.html "PostgreSQL 19.0 Documentation"){accesskey="h"}                                       [pg_resetwal]{.application}
  --------------------------------------------------------------------------- ----------------------------------------------------------------------------- -----------------------------------------------------------
:::
:::::::::::::::::::::::::::::::::::

::: {#docComments}
## Submit correction

If you see anything in the documentation that is not correct, does not match your experience with the particular feature or requires further clarification, please use [this form](/account/comments/new/19/app-pg-ctl.html/){rel="nofollow"} to report a documentation issue.
:::
::::::::::::::::::::::::::::::::::::::::::::::::::
:::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::

::: container
[Policies](/about/policies/) \| [Code of Conduct](/about/policies/coc/) \| [About PostgreSQL](/about/) \| [Contact](/about/contact/)\

Copyright © 1996-2026 The PostgreSQL Global Development Group
:::
