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

## Install on the Docker server (frappe_docker)

1. Put this folder in a GitHub repository named `dune_code`.
2. On the server, add swap so the build does not run out of memory:
   ```
   fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
   echo '/swapfile none swap sw 0 0' >> /etc/fstab
   ```
3. Build an image with ERPNext + dune_code (replace YOUR-GITHUB-USER; for a private repo use `https://TOKEN@github.com/...`):
   ```
   cd ~/frappe_docker
   export APPS_JSON='[{"url":"https://github.com/frappe/erpnext","branch":"version-16"},{"url":"https://github.com/YOUR-GITHUB-USER/dune_code","branch":"main"}]'
   export APPS_JSON_BASE64=$(echo ${APPS_JSON} | base64 -w 0)
   docker build \
     --build-arg=FRAPPE_PATH=https://github.com/frappe/frappe \
     --build-arg=FRAPPE_BRANCH=version-16 \
     --build-arg=APPS_JSON_BASE64=$APPS_JSON_BASE64 \
     --tag=dunecode/erp:latest \
     --file=images/custom/Containerfile .
   ```
4. Point the compose file at the new image and restart:
   ```
   sed -i 's#image: frappe/erpnext:[^ ]*#image: dunecode/erp:latest#' pwd.yml
   docker compose -f pwd.yml up -d
   ```
5. Install the app on the site:
   ```
   docker compose -f pwd.yml exec backend bench --site frontend install-app dune_code
   docker compose -f pwd.yml exec backend bench --site frontend migrate
   ```
6. Open the ERP, press Ctrl+Shift+R once, and go to `/app/dunecode-home`.

Branch names (`version-16`) and the Containerfile path follow the frappe_docker project at the time of writing; check its README if a command fails.
