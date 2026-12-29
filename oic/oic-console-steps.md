# OIC console steps (you do these in the Oracle Integration page)

Everything below happens in the OIC console. You never open ERPNext or OpenProject. The two web addresses are just text you type into forms.

Tokens are not written here. You already have them from the `ssh ... sudo cat` command:
- ERPNext token = the part after `erp_integration_token=` (looks like `key:secret`)
- OpenProject token = the part after `op_sync_api_token=` (starts with `opapi-`)

---

## Part 1. Connection to ERPNext

Menu: **Integrations → Connections → Create**

| Field | Type this |
|---|---|
| Adapter | REST (search "REST", select, then Select) |
| Name | `HARBOR_ERPNEXT` |
| Role | Invoke |

Click **Create**. On the next page:

| Field | Type this |
|---|---|
| Connection Type | REST API Base URL |
| Connection URL | `https://erp.<VM-IP-DASHED>.sslip.io` |
| Security Policy | API Key Based Authentication |
| API Key | `Authorization` |
| API Key Value | `token ` + your ERPNext token (the word token, one space, then key:secret) |
| Show API Key As | Header |

Click **Save**, then **Test**. Tell me the result.

---

## Part 2. Connection to OpenProject

Menu: **Integrations → Connections → Create**

| Field | Type this |
|---|---|
| Adapter | REST |
| Name | `HARBOR_OPENPROJECT` |
| Role | Invoke |

Click **Create**. On the next page:

| Field | Type this |
|---|---|
| Connection Type | REST API Base URL |
| Connection URL | `https://op.<VM-IP-DASHED>.sslip.io` |
| Security Policy | Basic Authentication |
| Username | `apikey` |
| Password | your OpenProject token (starts with `opapi-`) |

Click **Save**, then **Test**. Tell me the result.

---

## Part 3. The integration (do this after both tests pass)

Menu: **Integrations → Integrations → Create → App Driven Orchestration**. Name it `HARBOR_DELIVERY_SYNC`.

Build these steps in order:

1. **Trigger:** REST adapter, endpoint `/delivery-reviews/sync`, method POST. Request body example `{"reviewId":"PDR-00001"}`.
2. **Call ERPNext** (`HARBOR_ERPNEXT`): GET `/api/resource/Procurement%20Delivery%20Review/{reviewId}`, using the reviewId from the trigger.
3. **Check:** only continue if all of these hold: `workflow_state` = `Approved`, `project_key` = `DEMO-CONSTR-001`, `item_code` = `STEEL-GRADE-S`, `quantity` = `1000`, `uom` = `Metric Ton`. Otherwise return `REJECTED` and stop.
4. **Call OpenProject** (`HARBOR_OPENPROJECT`): GET `/api/v3/work_packages/76`. Keep the `lockVersion` it returns.
5. **Call OpenProject:** PATCH `/api/v3/work_packages/76` with body `{"lockVersion": <from step 4>, "customField2": "<revised_delivery_date from step 2>"}`. Send nothing else.
6. **Call OpenProject:** GET `/api/v3/work_packages/76` again compare `customField2` with the review's `revised_delivery_date`, and return the result (see `response.json`).

Then **Activate**.

Why only `customField2`: the OpenProject token is able to change dates too, so the flow must not send any date fields.
