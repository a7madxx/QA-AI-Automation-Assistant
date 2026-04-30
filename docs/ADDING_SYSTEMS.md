# Adding Target Systems

Target systems are listed in `config/systems.json`.

Each system owns:

- `id`
- `name`
- `environment`
- `baseUrl`
- `generatedTestsPath`
- `runsPath`
- roles
- discovery policy

Secrets are not stored in this file. Role credentials reference environment variable names:

```json
{
  "roleId": "admin",
  "usernameEnv": "ASAS_LMS_ADMIN_USERNAME",
  "passwordEnv": "ASAS_LMS_ADMIN_PASSWORD"
}
```

Put actual values in `.env`:

```env
GEMINI_API_KEY=
ASAS_LMS_ADMIN_USERNAME=
ASAS_LMS_ADMIN_PASSWORD=
```

To add another system, append a new object to `systems`, give it a unique `id`, then set `activeSystemId` to that id when you want the GUI and runs to use it.

Discovery policies can include conditional rules. ASAS LMS currently allows delete only when the target text clearly indicates an inactive item:

```json
{
  "actionTextPattern": "delete",
  "allowWhenTextPattern": "inactive",
  "description": "Delete actions are allowed only when the target item is clearly inactive."
}
```

