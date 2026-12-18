### #2 Set utf8 as default encoding for new databases
state: closed  opened: 2024-04-08T01:04:38Z  by: aaron-siegel

This is necessary to prevent Windows systems from defaulting to Windows-specific character encodings. (It should be a no-op on Mac/Linux, which default to utf8 anyway.)

### #3 How to keep PostgresServer running
state: closed  opened: 2024-05-02T09:49:06Z  by: giselle197

Thanks for this incredible work on helping me circumvent the sudo privilege and giving me a quick start to use the postgres db!

I transformed https://colab.research.google.com/github/orm011/pgserver/blob/master/pgserver-example.ipynb into a Python script (pgserver_example.py) and executing it.

Although I've set the cleanup_mode:
```python
import pgserver
srv = pgserver.get_server('./mypgdata', cleanup_mode=None)

from sqlalchemy_utils import create_database, database_exists
from sqlalchemy import create_engine

dburi = srv.get_uri(database='mydb')
print(dburi)
if not database_exists(dburi):
    create_database(dburi)
engine = create_engine(dburi)
```
The service stops after this script finished. I'm wondering how I can keep the PostgresServer running, similar to how fastapi occupies a terminal.

Thanks again for your help!

### #5 Customize location of runtime dir
state: open  opened: 2024-11-13T05:14:17Z  by: jannyware-inc

I'm running into an issue where pgserver fails to start for unprivileged users on RHEL 9. Upon server setup it will fail with `PermissionError: [Errno 13]: Permission denied: b'/run/user/0/python_PostgresServer'`. I believe this is due to platformdirs incorrectly resolving a directory and not the fault of pgserver. I can workaround by running under my user `$ export XDG_RUNTIME_DIR=/home/admin`, but I would like to eliminate the need for this, possibly by using the 'env' parameter of subprocess.run() which spawns the PG server.

![image](https://github.com/user-attachments/assets/ebaa66aa-a2ae-4570-b8d8-746241e4ba20)

### #6 Failed to start on intel mac running 14.4
state: open  opened: 2024-12-05T15:15:19Z  by: HonakerM

When trying to start the pgserver I am getting the following error on macos 14.
```
Failed postgres command (1, ['/Users/michaelhonaker/.pyenv/versions/wdu-2.0/lib/python3.11/site-packages/pgserver/pginstall/bin/initdb', '-D', '/private/var/folders/bl/7bs4d4z53blc6y7pn118vs780000gn/T/tmpvomlgq3v', '--auth=trust', '--auth-local=trust', '--encoding=utf8', '-U', 'postgres']) with kwargs: `{'user': None}`:
error:
Command '['/Users/michaelhonaker/.pyenv/versions/wdu-2.0/lib/python3.11/site-packages/pgserver/pginstall/bin/initdb', '-D', '/private/var/folders/bl/7bs4d4z53blc6y7pn118vs780000gn/T/tmpvomlgq3v', '--auth=trust', '--auth-local=trust', '--encoding=utf8', '-U', 'postgres']' returned non-zero exit status 1.
stdout:
The files belonging to this database system will be owned by user "michaelhonaker".
This user must also own the server process.

The database cluster will be initialized with locale "en_US.UTF-8".
The default text search configuration will be set to "english".

Data page checksums are disabled.

fixing permissions on existing directory /private/var/folders/bl/7bs4d4z53blc6y7pn118vs780000gn/T/tmpvomlgq3v ... ok
creating subdirectories ... ok
selecting dynamic shared memory implementation ... posix
selecting default max_connections ... 20
selecting default shared_buffers ... 400kB
selecting default time zone ... US/Eastern
creating configuration files ... ok
running bootstrap script ... 
---
stderr:
2024-12-05 10:13:13.610 EST [95679] FATAL:  could not open directory "/Users/michaelhonaker/.pyenv/versions/3.11.1/envs/wdu-2.0/lib/python3.11/site-packages/pgserver/pginstall/share/postgresql/timezonesets": No such file or directory
2024-12-05 10:13:13.610 EST [95679] HINT:  This may indicate an incomplete PostgreSQL installation, or that the file "/Users/michaelhonaker/.pyenv/versions/3.11.1/envs/wdu-2.0/lib/python3.11/site-packages/pgserver/pginstall/bin/postgres" has been moved away from its proper location.
child process exited with exit code 1
initdb: removing contents of data directory "/private/var/folders/bl/7bs4d4z53blc6y7pn118vs780000gn/T/tmpvomlgq3v"
```

CC: @orm011

### #7 support python 3.13
state: open  opened: 2024-12-11T21:53:16Z  by: sarahwooders

Hello! Would it be possible to run pgserver with Python 3.13?

### #8 Support choosing specific port when running get_server()
state: open  opened: 2025-04-03T10:26:49Z  by: bweisscyberark



### #11 Windows builds are broken
state: closed  opened: 2025-08-24T22:19:57Z  by: adsharma

Not clear if they were working before my changes.

Current breakage:
https://github.com/adsharma/pgserver/actions/runs/17194383449/job/48774327673
