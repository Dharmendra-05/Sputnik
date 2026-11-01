# 🏛️ ABV-IIITM Gwalior Official Website Audit
## Forensic Analysis of 931 Broken Links, Stale Assets, Architectural Flaws & Institutional Remediation Advisory

> **Document Type:** Institutional Web Systems Forensic Audit & Quality Advisory  
> **Target Asset:** Official Institute Web Portal (`https://www.iiitm.ac.in` & associated subdomains)  
> **Authors:** Dharmendra Pradhan · Ajay Choudhary · Srinjan Sanyal (*Sputnik Research Team*)  
> **Academic Context:** ES514 Machine Learning Techniques | ABV-IIITM Gwalior  
> **Audit Period:** October 2026  
> **Audit Methodology:** Automated BFS Crawl (2,324 URIs traversed), HTTP Status Probing, DOM Tree Parsing, and Static Graph Analysis  

---

## Executive Summary & Value Proposition

During the data collection phase for **Project Sputnik** (an AI-driven statistical machine learning campus knowledge companion and topological navigation engine for ABV-IIITM Gwalior), an exhaustive automated crawl of the institute's official web portal (`https://www.iiitm.ac.in`) was conducted.

The crawler traversed **2,324 distinct uniform resource identifiers (URIs)**. The audit uncovered significant structural health, content integrity, and web architectural issues:
- **931 requests failed completely (40.06% failure rate)** across the university website.
- **325 official PDF documents** linked directly from public student and faculty pages returned `HTTP 404 Not Found`.
- **224 faculty and administrative staff profile pages** linked from departmental directories returned `HTTP 404 Not Found`.
- **258 pairs of duplicate pages (38.2% of all scraped HTML pages)** exist because the web server serves identical content under two competing URL schemes (`/index.php/path` vs `/path`).
- **141 path-explosion request loops** were triggered by relative link resolution errors on legacy `.php` pages.
- **4 critical server timeout failures** occurred due to active hyperlinks pointing to the dead legacy subdomain `old.iiitm.ac.in`.

### Why Fixing These Website Flaws Directly Profits ABV-IIITM Gwalior

Remediating these website flaws is not merely an aesthetic cleanup; it produces direct, measurable institutional, academic, and financial benefits:

| Strategic Dimension | How the Current Flaws Harm ABV-IIITM | Measurable Institutional Benefit of Remediation |
|:---|:---|:---|
| **1. NIRF, NAAC & NBA Accreditation** | Mandatory public disclosures (suo-moto declarations, statutory ordinances, RTI notices, financial accounts) contain broken 404 PDF links. NAAC and NIRF evaluators audit website transparency. | Eliminates compliance score penalties in the **Governance, Leadership and Management** criteria of NAAC/NBA and ensures 100% RTI Act (Section 4) compliance. |
| **2. Global Search Engine Optimization (SEO & Ranking)** | Search crawlers (Googlebot, Bingbot) allocate a limited "crawl budget". A 40.1% 404 error rate heavily penalizes domain authority and drops IIITM Gwalior in international university rankings (e.g. Webometrics). | Maximizes Google PageRank, consolidates authority under canonical URLs, and guarantees search engines index newly published faculty research and admissions brochures. |
| **3. Student Admissions & Institutional Prestige** | Prospective candidates for JEE Main (CSAB/JoSAA), GATE (CCMT), and CAT/CMAT navigating the site encounter broken faculty profiles and missing seat matrix PDFs, creating doubts about administrative competence. | Elevates institutional credibility, boosts applicant trust, and improves prospective student inquiry conversion rates. |
| **4. Cybersecurity & Broken Link Hijacking** | Orphaned hyperlinks pointing to dead subdomains or unverified external strings (e.g. relative ORCID tokens) create attack surfaces for **Broken Link Hijacking (BLH)** and malicious domain squatting. | Hardens institutional perimeter security against phishing campaigns and unauthorized brand impersonation. |
| **5. Server Infrastructure & Bandwidth Efficiency** | 258 duplicate pages and endless relative path loops (`course-learning.php`) waste server CPU cycles, tie up Apache/Nginx worker threads, and trigger 60-second connection timeout hangs. | Reduces server hosting costs, prevents denial-of-service degradation during peak admissions traffic, and slashes server memory overhead. |

---

## 📊 Comprehensive Failure Classification of the 931 Failed URLs

The 931 failed crawl attempts were probed and classified into 9 structural failure categories:

```
┌──────────────────────────────────────────────────────────────────────────┐
│                   Total Crawled URLs: 2,324                              │
├────────────────────────────────────────┬─────────────────────────────────┤
│ Successful URLs: 1,393 (59.94%)        │ Failed / Broken: 931 (40.06%)   │
│  - HTML Web Pages: 678                 │  - Missing PDFs: 325            │
│  - PDF Documents: 715 (344 unique)     │  - Broken Profiles: 224         │
│                                        │  - Relative Loop (PHP): 141     │
│                                        │  - Other Missing/404s: 94       │
│                                        │  - Legacy PHP Endpoints: 56     │
│                                        │  - Word Documents: 51           │
│                                        │  - Image Media Assets: 35       │
│                                        │  - Dead Subdomain: 4            │
│                                        │  - Typo URLs: 1                 │
└────────────────────────────────────────┴─────────────────────────────────┘
```

---

### Category 1: Missing University PDF Documents (325 Broken Links)
**Diagnostic Finding:** Public pages contain links to official PDF files inside `/public/uploads/media_uploads/` and `/public/minutes/` that do not exist on the filesystem and return `HTTP 404 Not Found`.

**Institutional Impact:** Critical student ordinances, tender notices, RTI disclosures, and faculty recruitment notifications cannot be downloaded by students or regulatory agencies.

#### Prominent Missing Documents:
| Broken URL | Document Title from Anchor Text | Category |
|:---|:---|:---|
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1772790060_iiit-act-2014.pdf` | IIIT Act 2014 (Statutory Parliament Act) | Legal / Statutory |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1768561422_mba-pg-ordinance--revised-july-2025.pdf` | MBA & PG Academic Ordinance (Revised July 2025) | Academics |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1768561107_up-ipg-ordinances-2025.pdf` | Integrated Post Graduate (IPG) Ordinances 2025 | Academics |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1772796470_benefit-and-incentives-to-faculty--staff.pdf` | Faculty Benefits and Incentive Schemes | Administration |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1785756695_nomination-of-the-first-appellate-authority-of-the-institute.pdf` | First Appellate Authority Nomination (RTI) | Governance |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1771311894_abv-iiitmg-accounts-fy-2023-24.pdf` | Annual Accounts Statement FY 2023-24 | Finance / Audit |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1772801729_bid-tender-details-1.pdf` | Official Bid & Tender Notice Sheet | Procurement |
| `https://www.iiitm.ac.in/public/uploads/media_uploads/1790316303_form-for-organizing-events.pdf` | Student Event Organization Requisition Form | Campus Life |
| `https://www.iiitm.ac.in/public/minutes/qrvr1b21t6avocm56doiihzdre7v3xo97lrpvij4.pdf` | Board of Governors (BoG) Formal Minutes | Governance |
| `https://www.iiitm.ac.in//public/uploads/media_uploads/1773138896_dual-degree-m-tech-and-ph-d----department-of-it-updated-2025.pdf` | M.Tech & Ph.D Dual Degree Curriculum (*Notice double slash `//public`*) | Curriculum |

---

### Category 2: Broken Faculty & Administration Profiles (224 Broken Links)
**Diagnostic Finding:** The faculty roster, adjunct directory, and administrative officer directories contain hyperlinks pointing to `/staff/faculty/...`, `/staff/adjunct/...`, and `/staff/administration/...` that throw `HTTP 404 Not Found`.

**Institutional Impact:** Prospective PhD students and research collaborators seeking contact with ABV-IIITM professors encounter dead error screens.

#### Representative Broken Profile URLs:
- `https://www.iiitm.ac.in/staff/faculty/dr-rahul-kala` *(Associate Professor, CSE)*
- `https://www.iiitm.ac.in/staff/faculty/dr-vivek-kumar-singh` *(Assistant Professor)*
- `https://www.iiitm.ac.in/staff/faculty/dr-bhanu-chander` *(Assistant Professor)*
- `https://www.iiitm.ac.in/staff/faculty/dr-alok-kumar-kamal` *(Faculty Member)*
- `https://www.iiitm.ac.in/staff/faculty/dr-vijay-rao-kumbhare` *(Faculty Member)*
- `https://www.iiitm.ac.in/staff/faculty/dr-praveen-kumar-singya` *(Faculty Member)*
- `https://www.iiitm.ac.in/staff/administration/shri-harsh-vardhan-singh` *(Administration)*
- `https://www.iiitm.ac.in/staff/administration/shri-hemant-singh` *(Administration)*
- `https://www.iiitm.ac.in/staff/adjunct/dr-sameep-mehta` *(Adjunct Faculty)*
- `https://www.iiitm.ac.in/staff/adjunct/dr-sanjay-k-bose` *(Adjunct Faculty)*
- `https://www.iiitm.ac.in/staff/adjunct/mr-ashish-nanjiani` *(Adjunct Faculty)*
- `https://www.iiitm.ac.in/staff/adjunct/mr-diptiman-purbey` *(Adjunct Faculty)*
- `https://www.iiitm.ac.in/staff/adjunct/dr-kamal-chandra-das` *(Adjunct Faculty)*

---

### Category 3: The Relative Path Resolution Loop Bug (141 Broken Requests)
**Diagnostic Finding:** Within navigation sidebars, the link to the course learning portal is authored as `<a href="course-learning.php">` without a leading root slash `/`.

**Institutional Impact:** Whenever a web crawler or visitor visits sub-directories, the browser resolves `course-learning.php` against the current path rather than institute root, generating an exponential cascade of non-existent URLs:
- Root: `https://www.iiitm.ac.in/course-learning.php` $\to$ `404 Not Found`
- Committees: `https://www.iiitm.ac.in/committees/course-learning.php` $\to$ `404 Not Found`
- Staff: `https://www.iiitm.ac.in/staff/course-learning.php` $\to$ `404 Not Found`
- Minutes: `https://www.iiitm.ac.in/minutes/course-learning.php` $\to$ `404 Not Found`
- Departments: `https://www.iiitm.ac.in/departments/course-learning.php` $\to$ `404 Not Found`
- Centres: `https://www.iiitm.ac.in/centres/course-learning.php` $\to$ `404 Not Found`
- Events: `https://www.iiitm.ac.in/events/course-learning.php` $\to$ `404 Not Found`
- News: `https://www.iiitm.ac.in/news/course-learning.php` $\to$ `404 Not Found`

---

### Category 4: The `index.php` Routing Alias & PageRank Dilution (258 Duplicate Pairs)
**Diagnostic Finding:** The web server (Apache/Nginx) serves the exact same web pages under two distinct URL prefixes:
1. `https://www.iiitm.ac.in/index.php/page-slug`
2. `https://www.iiitm.ac.in/page-slug`

**Data Evidence:** In our raw dataset, **258 exact duplicate file pairs** were discovered:
- `indexphp_campus_campus.txt` $\equiv$ `campus_campus.txt`
- `indexphp_gallery_lrc.txt` $\equiv$ `gallery_lrc.txt`
- `indexphp_campus_cultural-program.txt` $\equiv$ `campus_cultural-program.txt`
- `indexphp_ordinances-policies.txt` $\equiv$ `ordinances-policies.txt`
- `indexphp_suo-moto-declaration.txt` $\equiv$ `suo-moto-declaration.txt`

**Institutional Impact:** This violates Google Webmaster Best Practices. When identical pages exist at two URLs without a `<link rel="canonical">` tag, Google splits domain PageRank in half, lowers keyword rankings, and flags the site for duplicate content.

---

### Category 5: Dead Subdomain Hyperlinks (`old.iiitm.ac.in` - 4 Timeout Hangs)
**Diagnostic Finding:** Public institute pages contain active hyperlinks pointing to `https://old.iiitm.ac.in/`.

**Institutional Impact:** The server at `old.iiitm.ac.in` does not respond on port 443. Every request hangs for **60,000 to 65,000 milliseconds (over 1 full minute)** before crashing with a `ReadTimeout` error. Visitors clicking these links experience a frozen browser tab.

---

### Category 6: Broken Legacy PHP Endpoints (56 Broken URLs)
**Diagnostic Finding:** Outdated PHP script endpoints from an earlier CMS version remain hyperlinked in footers and archive widgets:
- `https://www.iiitm.ac.in/feedback.php`
- `https://www.iiitm.ac.in/page_not_found.php`
- `https://www.iiitm.ac.in/annual-reports.php`
- `https://www.iiitm.ac.in/minutes/minutes-bog.php`
- `https://www.iiitm.ac.in/news/recent-news.php`
- `https://www.iiitm.ac.in/events/recent-news.php`

---

### Category 7: Malformed External Anchor References & Syntactic Typos
**Diagnostic Finding:** 
1. **Relative ORCID References:** In faculty research papers, researchers authored ORCID IDs as `<a href="0000-0001-8372-4925">` without the `https://orcid.org/` prefix. The web server attempts to find this page locally:
   - `https://www.iiitm.ac.in/0000-0001-8372-4925` $\to$ `404 Not Found`
   - `https://www.iiitm.ac.in/0000-0002-9868-7925` $\to$ `404 Not Found`
2. **Anchor Typos in Web CMS:** A link meant to display faculty profile for Dr. K. V. Arya was authored as:
   - `https://www.iiitm.ac.in/index.php/en/component/splms/teacher/dr.kvarya` $\to$ `404 Not Found`
3. **Double Forward Slash Syntax:** Several media paths contain `//`:
   - `https://www.iiitm.ac.in//public/uploads/media_uploads/...` $\to$ Invalid URI pathing.

---

### Category 8: Stale & Superseded Documents (51 Historic PDFs)
**Diagnostic Finding:** Among the 344 downloaded PDFs, **51 documents date between 2013 and 2023**:
- `1771311549_Accounts-Book-2018-19.pdf`
- `1771311631_Accounts-Book-2019-20.pdf`
- `1771311839_Annual-Accounts-FY-2022-23-2.pdf`
- `1779189276_Fee-Structure-2022-2023-and-2024-new-f.pdf` *(Superceded fee schedules)*
- `1772791035_Purchase-Rules-26082022.pdf`
- `1780034306_Gunjan-2023.pdf`

**Institutional Recommendation:** Archive historical accounts and outdated fee structures under an explicit `/archive/` directory with clear date stamps to avoid misleading incoming students about current tuition fees.

---

## 🛠️ Concrete Technical Recommendations for the Institute Web Administrator

To resolve these issues and optimize the ABV-IIITM web presence, the Sputnik team recommends the following five high-impact engineering fixes:

### 1. Nginx / Apache Canonical URL Rewriting (Eliminates 258 Duplicates)
Configure the web server to issue an automatic `HTTP 301 Moved Permanently` redirect from any `/index.php/*` path to the clean route:
```nginx
# Nginx Configuration Example
location /index.php/ {
    rewrite ^/index.php/(.*)$ /$1 permanent;
}
```
Add `<link rel="canonical" href="https://www.iiitm.ac.in/path" />` in the HTML `<head>` template.

### 2. Global Search-and-Replace on Relative Links
Correct the course learning link in all navigation templates:
```diff
- <a href="course-learning.php">Course Learning</a>
+ <a href="/course-learning.php">Course Learning</a>
```
*(Or point directly to the current LMS portal if `course-learning.php` is deprecated).*

### 3. Implement Automatic External URL Protocol Enforcement
Ensure the CMS WYSIWYG editor prefixes external profile identifiers (ORCID, Google Scholar, ResearchGate) with `https://`:
```diff
- <a href="0000-0001-8372-4925">ORCID Profile</a>
+ <a href="https://orcid.org/0000-0001-8372-4925" target="_blank" rel="noopener noreferrer">ORCID Profile</a>
```

### 4. Media Upload Storage Sync & Integrity Verification
Run an automated reconciliation script on the production server comparing the database `media_uploads` table with `/public/uploads/media_uploads/` on disk to restore missing PDF documents or remove orphaned database links.

### 5. Decommission or Redirect the `old.iiitm.ac.in` DNS Record
Either terminate the DNS A-record for `old.iiitm.ac.in` or configure an immediate `301 Redirect` pointing to `https://www.iiitm.ac.in/`.

---

## 🚀 Impact on Project Sputnik

In Project Sputnik, we have taken immediate action to insulate our AI chatbot and ML pipeline from these upstream campus web issues:
1. **Scraper Hardening (Phase 1):** Configured URL canonicalization to strip `/index.php/`, blocked `old.iiitm.ac.in`, and filtered non-HTML assets.
2. **Grounding Verification:** Ensured our RAG and chatbot retrieval engines only cite verified, live `HTTP 200` university URLs, eliminating hallucinated or broken citations for students.

*Report compiled by the Sputnik Engineering Team. Ready for distribution to the Institute Web Management Committee.*
