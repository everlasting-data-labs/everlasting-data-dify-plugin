# Privacy Policy

**Live Web & Market Intelligence Suite** is a stateless Dify tool plugin that forwards user-initiated tool queries over HTTPS to five public Apify Actor endpoints under `https://everlasting-card--*.apify.actor` and the official Apify REST API at `https://api.apify.com`.

## Data Collected and Transmitted

When you authorize the plugin or invoke a tool, the plugin transmits only:
- Your **Apify API token** in the HTTP `Authorization: Bearer` header solely to authenticate requests with Apify.
- The **explicit tool parameters** you provide in your Dify workflow or agent prompt (such as company ATS slugs, public domains, Apple App Store / Google Play IDs, review keywords, or public PDF URLs).

The plugin does **not** collect personal data, telemetry, analytics, or usage profiles, and does **not** send data to any third-party service other than Apify (`*.apify.actor` and `api.apify.com`).

## Data Storage, Retention, and Logging

- **No Persistent Storage:** This plugin stores no API tokens, prompts, query parameters, or response payloads on disk or in external databases.
- **Credential Handling:** Your Apify API token is stored exclusively by your Dify instance's encrypted credential store and is never logged by this plugin.
- **Third-Party Retention:** Requests processed by Apify are governed by Apify's Terms of Service and Privacy Policy (`https://apify.com/privacy-policy`) and your own Apify account retention settings.

## Contact

For privacy or security inquiries, open an issue on the source repository (`https://github.com/everlasting-data-labs/everlasting-data-dify-plugin`) or contact `everlasting-data-labs@users.noreply.github.com`.
