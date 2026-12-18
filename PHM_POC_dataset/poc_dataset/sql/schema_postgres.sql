-- Palmetto Harbor Mutual POC (15 tables). PostgreSQL. Fictional data.
CREATE SCHEMA IF NOT EXISTS phm_poc;
SET search_path TO phm_poc;

CREATE TABLE product (
    product_code VARCHAR(10) NOT NULL,
    product_name VARCHAR(60),
    line_of_business VARCHAR(30),
    line_type VARCHAR(20),
    CONSTRAINT pk_product PRIMARY KEY (product_code)
);

CREATE TABLE coverage_type (
    coverage_code VARCHAR(20) NOT NULL,
    product_codes VARCHAR(10),
    coverage_name VARCHAR(90),
    coverage_group VARCHAR(20),
    CONSTRAINT pk_coverage_type PRIMARY KEY (coverage_code)
);

CREATE TABLE peril (
    peril_code VARCHAR(30) NOT NULL,
    peril_name VARCHAR(70),
    peril_category VARCHAR(20),
    is_cat_peril VARCHAR(10),
    applicable_products VARCHAR(30),
    CONSTRAINT pk_peril PRIMARY KEY (peril_code)
);

CREATE TABLE policy_form (
    form_id VARCHAR(10) NOT NULL,
    form_number VARCHAR(20),
    form_type VARCHAR(30),
    product_code VARCHAR(10),
    edition_date DATE,
    endorsement_code VARCHAR(10),
    form_name VARCHAR(70),
    use_from DATE,
    use_to DATE,
    pdf_file VARCHAR(50),
    CONSTRAINT pk_policy_form PRIMARY KEY (form_id)
);

CREATE TABLE catastrophe_event (
    cat_event_id VARCHAR(10) NOT NULL,
    event_name VARCHAR(40),
    event_type VARCHAR(20),
    start_date DATE,
    end_date DATE,
    affected_counties VARCHAR(70),
    pcs_style_code VARCHAR(20),
    bulletin_number VARCHAR(20),
    CONSTRAINT pk_catastrophe_event PRIMARY KEY (cat_event_id)
);

CREATE TABLE insured (
    insured_id INTEGER NOT NULL,
    insured_type VARCHAR(20),
    first_name VARCHAR(20),
    last_name VARCHAR(20),
    business_name VARCHAR(50),
    ssn VARCHAR(20),
    fein VARCHAR(20),
    date_of_birth DATE,
    email VARCHAR(50),
    phone VARCHAR(20),
    mailing_address VARCHAR(50),
    city VARCHAR(30),
    state VARCHAR(10),
    zip_code VARCHAR(10),
    county_fips VARCHAR(10),
    created_date DATE,
    CONSTRAINT pk_insured PRIMARY KEY (insured_id)
);

CREATE TABLE adjuster (
    adjuster_id INTEGER NOT NULL,
    first_name VARCHAR(20),
    last_name VARCHAR(20),
    adjuster_type VARCHAR(10),
    authority_limit NUMERIC(14,2),
    region VARCHAR(20),
    license_number VARCHAR(20),
    hire_date DATE,
    supervisor_id INTEGER,
    email VARCHAR(50),
    status VARCHAR(10),
    CONSTRAINT pk_adjuster PRIMARY KEY (adjuster_id)
);

CREATE TABLE policy (
    policy_id INTEGER NOT NULL,
    policy_number VARCHAR(30),
    insured_id INTEGER,
    product_code VARCHAR(10),
    effective_date DATE,
    expiration_date DATE,
    term_months INTEGER,
    renewal_of_policy_id INTEGER,
    policy_status VARCHAR(20),
    cancel_date DATE,
    cancel_reason VARCHAR(20),
    form_id VARCHAR(10),
    county_fips VARCHAR(10),
    written_premium NUMERIC(14,2),
    exposure_note VARCHAR(80),
    aop_deductible NUMERIC(14,2),
    hurricane_deductible_pct NUMERIC(6,2),
    named_storm_deductible_pct NUMERIC(6,2),
    installment_plan VARCHAR(20),
    CONSTRAINT pk_policy PRIMARY KEY (policy_id)
);

CREATE TABLE policy_coverage (
    policy_coverage_id INTEGER NOT NULL,
    policy_id INTEGER,
    coverage_code VARCHAR(20),
    limit_amount NUMERIC(14,2),
    limit_basis VARCHAR(30),
    deductible_amount NUMERIC(14,2),
    deductible_type VARCHAR(30),
    deductible_pct NUMERIC(6,2),
    premium NUMERIC(14,2),
    CONSTRAINT pk_policy_coverage PRIMARY KEY (policy_coverage_id)
);

CREATE TABLE policy_endorsement (
    endorsement_id INTEGER NOT NULL,
    policy_id INTEGER,
    form_id VARCHAR(10),
    endorsement_code VARCHAR(10),
    effective_date DATE,
    added_premium NUMERIC(14,2),
    CONSTRAINT pk_policy_endorsement PRIMARY KEY (endorsement_id)
);

CREATE TABLE claim (
    claim_id INTEGER NOT NULL,
    claim_number VARCHAR(20),
    policy_id INTEGER,
    loss_date DATE,
    report_date DATE,
    peril_code VARCHAR(30),
    cat_event_id VARCHAR(10),
    loss_description VARCHAR(140),
    claim_status VARCHAR(20),
    closure_reason VARCHAR(30),
    denial_reason_code VARCHAR(40),
    closed_date DATE,
    reopened_flag VARCHAR(10),
    assigned_adjuster_id INTEGER,
    siu_adjuster_id INTEGER,
    attorney_rep_flag VARCHAR(10),
    public_adjuster_flag VARCHAR(10),
    litigation_flag VARCHAR(10),
    fraud_score NUMERIC(5,3),
    gross_loss_estimate NUMERIC(14,2),
    total_paid_indemnity NUMERIC(14,2),
    total_paid_expense NUMERIC(14,2),
    outstanding_reserve NUMERIC(14,2),
    total_incurred NUMERIC(14,2),
    created_ts TIMESTAMP,
    CONSTRAINT pk_claim PRIMARY KEY (claim_id)
);

CREATE TABLE claim_coverage (
    claim_coverage_id INTEGER NOT NULL,
    claim_id INTEGER,
    policy_coverage_id INTEGER,
    coverage_code VARCHAR(20),
    coverage_decision VARCHAR(30),
    decision_reason_code VARCHAR(40),
    form_reference VARCHAR(70),
    loss_amount NUMERIC(14,2),
    deductible_applied NUMERIC(14,2),
    limit_applied NUMERIC(14,2),
    payable_amount NUMERIC(14,2),
    CONSTRAINT pk_claim_coverage PRIMARY KEY (claim_coverage_id)
);

CREATE TABLE claim_reserve (
    reserve_id INTEGER NOT NULL,
    claim_id INTEGER,
    claim_coverage_id INTEGER,
    reserve_type VARCHAR(20),
    change_date DATE,
    change_amount NUMERIC(14,2),
    reserve_balance NUMERIC(14,2),
    set_by_adjuster_id INTEGER,
    reason VARCHAR(50),
    CONSTRAINT pk_claim_reserve PRIMARY KEY (reserve_id)
);

CREATE TABLE claim_payment (
    payment_id INTEGER NOT NULL,
    claim_id INTEGER,
    claim_coverage_id INTEGER,
    payment_type VARCHAR(20),
    payment_date DATE,
    payee_name VARCHAR(50),
    amount NUMERIC(14,2),
    check_number VARCHAR(10),
    payment_method VARCHAR(10),
    approved_by_adjuster_id INTEGER,
    payment_status VARCHAR(10),
    CONSTRAINT pk_claim_payment PRIMARY KEY (payment_id)
);

CREATE TABLE claim_note (
    note_id INTEGER NOT NULL,
    claim_id INTEGER,
    adjuster_id INTEGER,
    note_ts TIMESTAMP,
    note_type VARCHAR(20),
    note_text TEXT,
    CONSTRAINT pk_claim_note PRIMARY KEY (note_id)
);

ALTER TABLE adjuster ADD CONSTRAINT fk_adjuster_supervisor_id FOREIGN KEY (supervisor_id) REFERENCES adjuster (adjuster_id);
ALTER TABLE policy ADD CONSTRAINT fk_policy_insured_id FOREIGN KEY (insured_id) REFERENCES insured (insured_id);
ALTER TABLE policy ADD CONSTRAINT fk_policy_product_code FOREIGN KEY (product_code) REFERENCES product (product_code);
ALTER TABLE policy ADD CONSTRAINT fk_policy_form_id FOREIGN KEY (form_id) REFERENCES policy_form (form_id);
ALTER TABLE policy ADD CONSTRAINT fk_policy_renewal_of_policy_id FOREIGN KEY (renewal_of_policy_id) REFERENCES policy (policy_id);
ALTER TABLE policy_coverage ADD CONSTRAINT fk_policy_coverage_policy_id FOREIGN KEY (policy_id) REFERENCES policy (policy_id);
ALTER TABLE policy_coverage ADD CONSTRAINT fk_policy_coverage_coverage_code FOREIGN KEY (coverage_code) REFERENCES coverage_type (coverage_code);
ALTER TABLE policy_endorsement ADD CONSTRAINT fk_policy_endorsement_policy_id FOREIGN KEY (policy_id) REFERENCES policy (policy_id);
ALTER TABLE policy_endorsement ADD CONSTRAINT fk_policy_endorsement_form_id FOREIGN KEY (form_id) REFERENCES policy_form (form_id);
ALTER TABLE claim ADD CONSTRAINT fk_claim_policy_id FOREIGN KEY (policy_id) REFERENCES policy (policy_id);
ALTER TABLE claim ADD CONSTRAINT fk_claim_peril_code FOREIGN KEY (peril_code) REFERENCES peril (peril_code);
ALTER TABLE claim ADD CONSTRAINT fk_claim_cat_event_id FOREIGN KEY (cat_event_id) REFERENCES catastrophe_event (cat_event_id);
ALTER TABLE claim ADD CONSTRAINT fk_claim_assigned_adjuster_id FOREIGN KEY (assigned_adjuster_id) REFERENCES adjuster (adjuster_id);
ALTER TABLE claim ADD CONSTRAINT fk_claim_siu_adjuster_id FOREIGN KEY (siu_adjuster_id) REFERENCES adjuster (adjuster_id);
ALTER TABLE claim_coverage ADD CONSTRAINT fk_claim_coverage_claim_id FOREIGN KEY (claim_id) REFERENCES claim (claim_id);
ALTER TABLE claim_coverage ADD CONSTRAINT fk_claim_coverage_policy_coverage_id FOREIGN KEY (policy_coverage_id) REFERENCES policy_coverage (policy_coverage_id);
ALTER TABLE claim_coverage ADD CONSTRAINT fk_claim_coverage_coverage_code FOREIGN KEY (coverage_code) REFERENCES coverage_type (coverage_code);
ALTER TABLE claim_reserve ADD CONSTRAINT fk_claim_reserve_claim_id FOREIGN KEY (claim_id) REFERENCES claim (claim_id);
ALTER TABLE claim_reserve ADD CONSTRAINT fk_claim_reserve_claim_coverage_id FOREIGN KEY (claim_coverage_id) REFERENCES claim_coverage (claim_coverage_id);
ALTER TABLE claim_reserve ADD CONSTRAINT fk_claim_reserve_set_by_adjuster_id FOREIGN KEY (set_by_adjuster_id) REFERENCES adjuster (adjuster_id);
ALTER TABLE claim_payment ADD CONSTRAINT fk_claim_payment_claim_id FOREIGN KEY (claim_id) REFERENCES claim (claim_id);
ALTER TABLE claim_payment ADD CONSTRAINT fk_claim_payment_claim_coverage_id FOREIGN KEY (claim_coverage_id) REFERENCES claim_coverage (claim_coverage_id);
ALTER TABLE claim_payment ADD CONSTRAINT fk_claim_payment_approved_by_adjuster_id FOREIGN KEY (approved_by_adjuster_id) REFERENCES adjuster (adjuster_id);
ALTER TABLE claim_note ADD CONSTRAINT fk_claim_note_claim_id FOREIGN KEY (claim_id) REFERENCES claim (claim_id);
ALTER TABLE claim_note ADD CONSTRAINT fk_claim_note_adjuster_id FOREIGN KEY (adjuster_id) REFERENCES adjuster (adjuster_id);
