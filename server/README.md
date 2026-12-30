# Server on hold

The root URL configuration returns an unavailable response, including for report, admin, login and job routes. Django uses a dummy database backend. Worker callbacks and notification functions cannot deliver or retry messages. Keep the service offline, preserve pending work and do not restart previous workers, restore database access, seed, refresh or migrate the shared history.

Run the offline boundary tests from the repository root in a prepared environment with a disposable settings key. For example, in a new PowerShell session use

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:DJANGO_SECRET_KEY = 'offline-tests-only'
python server/manage.py test api
```

Historical examples, benchmark figures, credentials and deployment instructions from earlier revisions are withdrawn. See the [review record](../containment/PHASE1.md).
