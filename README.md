### Zoulway

Frappe App for end-to-end work management

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app zoulway
```

### One Compliance enquiry form

A public page at `/one-compliance` introduces One Compliance and collects enquiries. Each submission creates a **CRM Lead** and a **CRM Task** for the first call, plus a second **CRM Task** for the demo when a demo date is given. It needs [Frappe CRM](https://github.com/frappe/crm) on the same site.

1. Install Frappe CRM, then run `bench --site <site> migrate` and `bench build --app zoulway`.
2. Open **One Compliance Enquiry Settings** and choose who receives the enquiries.
3. Download the QR code from the same page. It uses the site's `host_name`, so set that before printing.

The page is a Vue 3 and frappe-ui app in `frontend/`. Run `yarn dev` there to work on it.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/zoulway
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
