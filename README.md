# dune_code: DUNE CODE ERP app for ERPNext

Custom Frappe app that turns ERPNext into the DUNE CODE business system.

## What it adds
- **Brand theme**: Deep Navy / Digital Cyan / Electric Blue, self-hosted Inter, Space Grotesk and Manrope fonts, dunecode wordmark, branded login page.
- **Dune Code Home** (`/app/dunecode-home`): one screen with live numbers (leads, deals, projects, tickets, cheques due, renewals due, money due, billed this month) and tiles that open every area inside the same tab.
- **CRM**: lead sources (Phone, WhatsApp, Instagram, Facebook, LinkedIn, TikTok, X, Email, Website, Referral, Walk-in, Google Ads), Service Interest field, Pipeline Stage field and a **Sales Pipeline** kanban board on Opportunity.
- **Services catalog**: 21 non-stock service items in 6 groups (Web Development, Business Systems, AI & Automation, Digital Growth, Support & Training, Hosting & Domains). No prices are set.
- **Client groups**: Website, ERP, Social Media, AI & Automation, Multi-Service.
- **Projects**: Service Line, Go-Live date, Free Support days and an automatic "Free Support Until" date.
- **Support tickets (Issue)**: Support Type filled automatically: AMC (active subscription), Free Support (inside the project's free period) or Billable; hours spent and billed tick.
- **Client Training Session**: date, trainer, attendees, topics, billable flag, client sign-off.
- **Service Renewal**: client domains, hosting, SSL, email, licences with status, calendar, reminders (30/15/7/1 days), "Renewed: extend one cycle" and "Create > Renewal Invoice" buttons.
- **Cheque Register**: received and issued cheques, status flow (Pending > Deposited > Cleared / Bounced; Issued > Presented > Cleared), overdue indicator, calendar view, reminders 3/1/0 days before the cheque date.
- **Accounts**: expense accounts (Hosting & Servers, Software Subscriptions, Advertising & Marketing, Freelancers & Contractors, Domain & SSL Costs, Communication & Internet, Office Rent, Bank Charges & Fees) and one cost center per service line, for profit per service line.

Setup data is only added if missing, so installing or migrating again does not create duplicates or overwrite your changes.

## Install on the Docker server (frappe_docker, pwd.yml setup)

Run on the server as root.

1. Add swap so the build does not run out of memory (once only):
   ```
   fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
   echo '/swapfile none swap sw 0 0' >> /etc/fstab
   ```
2. Build an image with ERPNext + dune_code:
   ```
   cd ~/frappe_docker
   cat > apps.json <<'JSON'
   [
     {"url": "https://github.com/frappe/erpnext", "branch": "version-16"},
     {"url": "https://github.com/786nishalk-commits/dune_code", "branch": "main"}
   ]
   JSON
   docker build \
     --build-arg=FRAPPE_PATH=https://github.com/frappe/frappe \
     --build-arg=FRAPPE_BRANCH=version-16 \
     --build-arg=CACHE_BUST="$(date +%s)" \
     --secret=id=apps_json,src=apps.json \
     --tag=dunecode/erp:latest \
     --file=images/layered/Containerfile .
   ```
3. Use the new image and restart:
   ```
   sed -i 's#image: frappe/erpnext:[^ ]*#image: dunecode/erp:latest#' pwd.yml
   docker compose -f pwd.yml up -d
   ```
4. Register and install the app on the site:
   ```
   docker compose -f pwd.yml exec backend bash -c 'printf "frappe\nerpnext\ndune_code\n" > sites/apps.txt'
   docker compose -f pwd.yml exec backend bench --site frontend migrate
   docker compose -f pwd.yml exec backend bench --site frontend install-app dune_code
   docker compose -f pwd.yml restart
   ```
5. Open the ERP, press Ctrl+Shift+R once, and go to `/app/dunecode-home`.

### Updating the Dune Code app (fast, with backup and rollback)
```
curl -fsSL https://raw.githubusercontent.com/786nishalk-commits/dune_code/main/update-erp.sh | bash
```
The company stamp and signature are uploaded on the Company record in the ERP. Never add them to this public repository.

### Updating ERPNext itself
Repeat step 2 (the build), then:
```
docker compose -f pwd.yml up -d
docker compose -f pwd.yml exec backend bench --site frontend migrate
```
