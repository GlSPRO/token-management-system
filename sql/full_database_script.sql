-- Full database schema script (SQLite)
-- Generated at: 2026-02-13T04:03:49
-- Source DB: db.sqlite3
PRAGMA foreign_keys = ON;

-- TABLE: audit_log
CREATE TABLE audit_log (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT,
          action TEXT,
          table_name TEXT,
          row_id TEXT,
          changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          before_data TEXT,
          after_data TEXT
        );

-- TABLE: auth_group
CREATE TABLE "auth_group" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(150) NOT NULL UNIQUE);

-- TABLE: auth_group_permissions
CREATE TABLE "auth_group_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: auth_permission
CREATE TABLE "auth_permission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "content_type_id" integer NOT NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "codename" varchar(100) NOT NULL, "name" varchar(255) NOT NULL);

-- TABLE: auth_user
CREATE TABLE "auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "username" varchar(150) NOT NULL UNIQUE, "last_name" varchar(150) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL, "first_name" varchar(150) NOT NULL);

-- TABLE: auth_user_groups
CREATE TABLE "auth_user_groups" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: auth_user_user_permissions
CREATE TABLE "auth_user_user_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: django_admin_log
CREATE TABLE "django_admin_log" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "object_id" text NULL, "object_repr" varchar(200) NOT NULL, "action_flag" smallint unsigned NOT NULL CHECK ("action_flag" >= 0), "change_message" text NOT NULL, "content_type_id" integer NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "action_time" datetime NOT NULL);

-- TABLE: django_content_type
CREATE TABLE "django_content_type" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app_label" varchar(100) NOT NULL, "model" varchar(100) NOT NULL);

-- TABLE: django_migrations
CREATE TABLE "django_migrations" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app" varchar(255) NOT NULL, "name" varchar(255) NOT NULL, "applied" datetime NOT NULL);

-- TABLE: django_session
CREATE TABLE "django_session" ("session_key" varchar(40) NOT NULL PRIMARY KEY, "session_data" text NOT NULL, "expire_date" datetime NOT NULL);

-- TABLE: tokens_analyticssnapshot
CREATE TABLE "tokens_analyticssnapshot" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "as_of" datetime NOT NULL, "total_labels" integer unsigned NOT NULL CHECK ("total_labels" >= 0), "total_investors" integer unsigned NOT NULL CHECK ("total_investors" >= 0), "label_inventory" decimal NOT NULL, "investor_inventory" decimal NOT NULL, "average_price" decimal NOT NULL, "notes" varchar(255) NOT NULL, "payload" text NOT NULL CHECK ((JSON_VALID("payload") OR "payload" IS NULL)), "created_at" datetime NOT NULL, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_announcement
CREATE TABLE "tokens_announcement" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(200) NOT NULL, "message" text NOT NULL, "audience" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "issuer_id" bigint NOT NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_dealemitterlabel
CREATE TABLE "tokens_dealemitterlabel" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "amount" decimal NOT NULL, "price_per_token" decimal NOT NULL, "created_at" datetime NOT NULL, "emitter_id" bigint NOT NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED, "label_id" bigint NOT NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_deallabelinvestor
CREATE TABLE "tokens_deallabelinvestor" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "amount" decimal NOT NULL, "price_per_token" decimal NOT NULL, "created_at" datetime NOT NULL, "investor_id" bigint NOT NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "label_id" bigint NOT NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_dividendpayout
CREATE TABLE "tokens_dividendpayout" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "holding_quantity" decimal NOT NULL, "payout_amount" decimal NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "paid_at" datetime NULL, "investor_id" bigint NOT NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "schedule_id" bigint NOT NULL REFERENCES "tokens_dividendschedule" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_dividendschedule
CREATE TABLE "tokens_dividendschedule" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "percentage" decimal NOT NULL, "scheduled_for" datetime NOT NULL, "description" varchar(255) NOT NULL, "status" varchar(20) NOT NULL, "executed_at" datetime NULL, "created_at" datetime NOT NULL, "created_by_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_emission
CREATE TABLE "tokens_emission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "amount" decimal NOT NULL, "price_per_token" decimal NOT NULL, "comment" varchar(255) NOT NULL, "created_at" datetime NOT NULL, "issuer_id" bigint NOT NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_holding
CREATE TABLE "tokens_holding" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity" decimal NOT NULL, "investor_id" bigint NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "label_id" bigint NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_investor
CREATE TABLE "tokens_investor" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(200) NOT NULL, "cash_balance" decimal NOT NULL);

-- TABLE: tokens_investorbalance
CREATE TABLE "tokens_investorbalance" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "amount" decimal NOT NULL, "invested_sum" decimal NOT NULL, "updated_at" datetime NOT NULL, "investor_id" bigint NOT NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_issuer
CREATE TABLE "tokens_issuer" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(200) NOT NULL, "cash_balance" decimal NOT NULL);

-- TABLE: tokens_label
CREATE TABLE "tokens_label" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(200) NOT NULL, "cash_balance" decimal NOT NULL, "avatar_url" varchar(200) NOT NULL, "popularity_score" decimal NOT NULL, "profitability_score" decimal NOT NULL, "sales_limit" decimal NOT NULL, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "primary_token_id" bigint NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED, "token_display_name" varchar(200) NOT NULL);

-- TABLE: tokens_labelbalance
CREATE TABLE "tokens_labelbalance" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "amount" decimal NOT NULL, "updated_at" datetime NOT NULL, "label_id" bigint NOT NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_payout
CREATE TABLE "tokens_payout" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "amount" decimal NOT NULL, "percent" decimal NOT NULL, "payout_sum" decimal NOT NULL, "created_at" datetime NOT NULL, "investor_id" bigint NOT NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_pricehistory
CREATE TABLE "tokens_pricehistory" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "price" decimal NOT NULL, "created_at" datetime NOT NULL, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_token
CREATE TABLE "tokens_token" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(200) NOT NULL, "symbol" varchar(20) NOT NULL, "max_supply" decimal NULL, "total_minted" decimal NOT NULL, "price" decimal NOT NULL, "issuer_id" bigint NOT NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED, "created_at" datetime NOT NULL, "description" text NOT NULL, "is_active" bool NOT NULL, "base_price" decimal NOT NULL);

-- TABLE: tokens_tokencreationrequest
CREATE TABLE "tokens_tokencreationrequest" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "token_name" varchar(200) NOT NULL, "symbol" varchar(20) NOT NULL, "quantity" decimal NOT NULL, "price" decimal NOT NULL, "description" text NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "issuer_id" bigint NOT NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED, "label_id" bigint NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_tokenorder
CREATE TABLE "tokens_tokenorder" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "order_type" varchar(32) NOT NULL, "status" varchar(20) NOT NULL, "quantity" decimal NOT NULL, "price_per_unit" decimal NOT NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "processed_at" datetime NULL, "created_by_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "investor_id" bigint NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "issuer_id" bigint NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED, "label_id" bigint NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED, "investment_amount" decimal NULL, "investment_term_days" integer unsigned NULL CHECK ("investment_term_days" >= 0), "reserved_amount" decimal NOT NULL, "paid_at" datetime NULL, "payment_method" varchar(16) NOT NULL, "payment_reference" varchar(255) NOT NULL);

-- TABLE: tokens_transaction
CREATE TABLE "tokens_transaction" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "tx_type" varchar(40) NOT NULL, "quantity" decimal NOT NULL, "price_per_unit" decimal NOT NULL, "created_at" datetime NOT NULL, "from_name" varchar(200) NULL, "to_name" varchar(200) NULL, "token_id" bigint NOT NULL REFERENCES "tokens_token" ("id") DEFERRABLE INITIALLY DEFERRED);

-- TABLE: tokens_userpreference
CREATE TABLE "tokens_userpreference" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "theme" varchar(20) NOT NULL, "date_format" varchar(20) NOT NULL, "number_format" varchar(20) NOT NULL, "page_size" integer unsigned NOT NULL CHECK ("page_size" >= 0), "default_currency" varchar(10) NOT NULL, "hotkeys" text NOT NULL CHECK ((JSON_VALID("hotkeys") OR "hotkeys" IS NULL)), "saved_filters" text NOT NULL CHECK ((JSON_VALID("saved_filters") OR "saved_filters" IS NULL)), "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "user_id" integer NOT NULL UNIQUE REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "time_format" varchar(10) NOT NULL, "telegram_chat_id" varchar(32) NOT NULL);

-- TABLE: tokens_userprofile
CREATE TABLE "tokens_userprofile" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "role" varchar(20) NOT NULL, "investor_id" bigint NULL REFERENCES "tokens_investor" ("id") DEFERRABLE INITIALLY DEFERRED, "issuer_id" bigint NULL REFERENCES "tokens_issuer" ("id") DEFERRABLE INITIALLY DEFERRED, "label_id" bigint NULL REFERENCES "tokens_label" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL UNIQUE REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);

-- INDEX: auth_group_permissions_group_id_b120cbf9
CREATE INDEX "auth_group_permissions_group_id_b120cbf9" ON "auth_group_permissions" ("group_id");

-- INDEX: auth_group_permissions_group_id_permission_id_0cd325b0_uniq
CREATE UNIQUE INDEX "auth_group_permissions_group_id_permission_id_0cd325b0_uniq" ON "auth_group_permissions" ("group_id", "permission_id");

-- INDEX: auth_group_permissions_permission_id_84c5c92e
CREATE INDEX "auth_group_permissions_permission_id_84c5c92e" ON "auth_group_permissions" ("permission_id");

-- INDEX: auth_permission_content_type_id_2f476e4b
CREATE INDEX "auth_permission_content_type_id_2f476e4b" ON "auth_permission" ("content_type_id");

-- INDEX: auth_permission_content_type_id_codename_01ab375a_uniq
CREATE UNIQUE INDEX "auth_permission_content_type_id_codename_01ab375a_uniq" ON "auth_permission" ("content_type_id", "codename");

-- INDEX: auth_user_groups_group_id_97559544
CREATE INDEX "auth_user_groups_group_id_97559544" ON "auth_user_groups" ("group_id");

-- INDEX: auth_user_groups_user_id_6a12ed8b
CREATE INDEX "auth_user_groups_user_id_6a12ed8b" ON "auth_user_groups" ("user_id");

-- INDEX: auth_user_groups_user_id_group_id_94350c0c_uniq
CREATE UNIQUE INDEX "auth_user_groups_user_id_group_id_94350c0c_uniq" ON "auth_user_groups" ("user_id", "group_id");

-- INDEX: auth_user_user_permissions_permission_id_1fbb5f2c
CREATE INDEX "auth_user_user_permissions_permission_id_1fbb5f2c" ON "auth_user_user_permissions" ("permission_id");

-- INDEX: auth_user_user_permissions_user_id_a95ead1b
CREATE INDEX "auth_user_user_permissions_user_id_a95ead1b" ON "auth_user_user_permissions" ("user_id");

-- INDEX: auth_user_user_permissions_user_id_permission_id_14a6b632_uniq
CREATE UNIQUE INDEX "auth_user_user_permissions_user_id_permission_id_14a6b632_uniq" ON "auth_user_user_permissions" ("user_id", "permission_id");

-- INDEX: django_admin_log_content_type_id_c4bce8eb
CREATE INDEX "django_admin_log_content_type_id_c4bce8eb" ON "django_admin_log" ("content_type_id");

-- INDEX: django_admin_log_user_id_c564eba6
CREATE INDEX "django_admin_log_user_id_c564eba6" ON "django_admin_log" ("user_id");

-- INDEX: django_content_type_app_label_model_76bd3d3b_uniq
CREATE UNIQUE INDEX "django_content_type_app_label_model_76bd3d3b_uniq" ON "django_content_type" ("app_label", "model");

-- INDEX: django_session_expire_date_a5c62663
CREATE INDEX "django_session_expire_date_a5c62663" ON "django_session" ("expire_date");

-- INDEX: tokens_anal_as_of_02ccd7_idx
CREATE INDEX "tokens_anal_as_of_02ccd7_idx" ON "tokens_analyticssnapshot" ("as_of");

-- INDEX: tokens_analyticssnapshot_token_id_aba7209e
CREATE INDEX "tokens_analyticssnapshot_token_id_aba7209e" ON "tokens_analyticssnapshot" ("token_id");

-- INDEX: tokens_analyticssnapshot_token_id_as_of_969e4901_uniq
CREATE UNIQUE INDEX "tokens_analyticssnapshot_token_id_as_of_969e4901_uniq" ON "tokens_analyticssnapshot" ("token_id", "as_of");

-- INDEX: tokens_announcement_issuer_id_40066312
CREATE INDEX "tokens_announcement_issuer_id_40066312" ON "tokens_announcement" ("issuer_id");

-- INDEX: tokens_dealemitterlabel_emitter_id_87c72d4a
CREATE INDEX "tokens_dealemitterlabel_emitter_id_87c72d4a" ON "tokens_dealemitterlabel" ("emitter_id");

-- INDEX: tokens_dealemitterlabel_label_id_42034f8b
CREATE INDEX "tokens_dealemitterlabel_label_id_42034f8b" ON "tokens_dealemitterlabel" ("label_id");

-- INDEX: tokens_dealemitterlabel_token_id_9f1ec921
CREATE INDEX "tokens_dealemitterlabel_token_id_9f1ec921" ON "tokens_dealemitterlabel" ("token_id");

-- INDEX: tokens_deallabelinvestor_investor_id_80f06ed2
CREATE INDEX "tokens_deallabelinvestor_investor_id_80f06ed2" ON "tokens_deallabelinvestor" ("investor_id");

-- INDEX: tokens_deallabelinvestor_label_id_5d63c72e
CREATE INDEX "tokens_deallabelinvestor_label_id_5d63c72e" ON "tokens_deallabelinvestor" ("label_id");

-- INDEX: tokens_deallabelinvestor_token_id_6981c34b
CREATE INDEX "tokens_deallabelinvestor_token_id_6981c34b" ON "tokens_deallabelinvestor" ("token_id");

-- INDEX: tokens_dividendpayout_investor_id_bc575fff
CREATE INDEX "tokens_dividendpayout_investor_id_bc575fff" ON "tokens_dividendpayout" ("investor_id");

-- INDEX: tokens_dividendpayout_schedule_id_f1e7f5a5
CREATE INDEX "tokens_dividendpayout_schedule_id_f1e7f5a5" ON "tokens_dividendpayout" ("schedule_id");

-- INDEX: tokens_dividendpayout_schedule_id_investor_id_27ca0140_uniq
CREATE UNIQUE INDEX "tokens_dividendpayout_schedule_id_investor_id_27ca0140_uniq" ON "tokens_dividendpayout" ("schedule_id", "investor_id");

-- INDEX: tokens_dividendschedule_created_by_id_3af391dd
CREATE INDEX "tokens_dividendschedule_created_by_id_3af391dd" ON "tokens_dividendschedule" ("created_by_id");

-- INDEX: tokens_dividendschedule_token_id_c690169b
CREATE INDEX "tokens_dividendschedule_token_id_c690169b" ON "tokens_dividendschedule" ("token_id");

-- INDEX: tokens_emission_issuer_id_9608c857
CREATE INDEX "tokens_emission_issuer_id_9608c857" ON "tokens_emission" ("issuer_id");

-- INDEX: tokens_emission_token_id_74349619
CREATE INDEX "tokens_emission_token_id_74349619" ON "tokens_emission" ("token_id");

-- INDEX: tokens_holding_investor_id_b6f5dce9
CREATE INDEX "tokens_holding_investor_id_b6f5dce9" ON "tokens_holding" ("investor_id");

-- INDEX: tokens_holding_label_id_6cc134de
CREATE INDEX "tokens_holding_label_id_6cc134de" ON "tokens_holding" ("label_id");

-- INDEX: tokens_holding_token_id_be4f022b
CREATE INDEX "tokens_holding_token_id_be4f022b" ON "tokens_holding" ("token_id");

-- INDEX: tokens_holding_token_id_investor_id_7e231f14_uniq
CREATE UNIQUE INDEX "tokens_holding_token_id_investor_id_7e231f14_uniq" ON "tokens_holding" ("token_id", "investor_id");

-- INDEX: tokens_holding_token_id_label_id_78784526_uniq
CREATE UNIQUE INDEX "tokens_holding_token_id_label_id_78784526_uniq" ON "tokens_holding" ("token_id", "label_id");

-- INDEX: tokens_investorbalance_investor_id_35f18642
CREATE INDEX "tokens_investorbalance_investor_id_35f18642" ON "tokens_investorbalance" ("investor_id");

-- INDEX: tokens_investorbalance_investor_id_token_id_7f700d13_uniq
CREATE UNIQUE INDEX "tokens_investorbalance_investor_id_token_id_7f700d13_uniq" ON "tokens_investorbalance" ("investor_id", "token_id");

-- INDEX: tokens_investorbalance_token_id_715a3f0b
CREATE INDEX "tokens_investorbalance_token_id_715a3f0b" ON "tokens_investorbalance" ("token_id");

-- INDEX: tokens_label_primary_token_id_a2a44ced
CREATE INDEX "tokens_label_primary_token_id_a2a44ced" ON "tokens_label" ("primary_token_id");

-- INDEX: tokens_labelbalance_label_id_3122fc87
CREATE INDEX "tokens_labelbalance_label_id_3122fc87" ON "tokens_labelbalance" ("label_id");

-- INDEX: tokens_labelbalance_label_id_token_id_0b570a24_uniq
CREATE UNIQUE INDEX "tokens_labelbalance_label_id_token_id_0b570a24_uniq" ON "tokens_labelbalance" ("label_id", "token_id");

-- INDEX: tokens_labelbalance_token_id_d37c0997
CREATE INDEX "tokens_labelbalance_token_id_d37c0997" ON "tokens_labelbalance" ("token_id");

-- INDEX: tokens_payout_investor_id_1a8cc2bc
CREATE INDEX "tokens_payout_investor_id_1a8cc2bc" ON "tokens_payout" ("investor_id");

-- INDEX: tokens_payout_token_id_cedef702
CREATE INDEX "tokens_payout_token_id_cedef702" ON "tokens_payout" ("token_id");

-- INDEX: tokens_pricehistory_token_id_c23fb25c
CREATE INDEX "tokens_pricehistory_token_id_c23fb25c" ON "tokens_pricehistory" ("token_id");

-- INDEX: tokens_toke_status_84a16c_idx
CREATE INDEX "tokens_toke_status_84a16c_idx" ON "tokens_tokenorder" ("status");

-- INDEX: tokens_toke_token_i_0b17dd_idx
CREATE INDEX "tokens_toke_token_i_0b17dd_idx" ON "tokens_tokenorder" ("token_id", "order_type");

-- INDEX: tokens_token_issuer_id_62f02119
CREATE INDEX "tokens_token_issuer_id_62f02119" ON "tokens_token" ("issuer_id");

-- INDEX: tokens_tokencreationrequest_issuer_id_c98f06fa
CREATE INDEX "tokens_tokencreationrequest_issuer_id_c98f06fa" ON "tokens_tokencreationrequest" ("issuer_id");

-- INDEX: tokens_tokencreationrequest_label_id_6a644e55
CREATE INDEX "tokens_tokencreationrequest_label_id_6a644e55" ON "tokens_tokencreationrequest" ("label_id");

-- INDEX: tokens_tokenorder_created_by_id_46b46417
CREATE INDEX "tokens_tokenorder_created_by_id_46b46417" ON "tokens_tokenorder" ("created_by_id");

-- INDEX: tokens_tokenorder_investor_id_e148ac4c
CREATE INDEX "tokens_tokenorder_investor_id_e148ac4c" ON "tokens_tokenorder" ("investor_id");

-- INDEX: tokens_tokenorder_issuer_id_24719095
CREATE INDEX "tokens_tokenorder_issuer_id_24719095" ON "tokens_tokenorder" ("issuer_id");

-- INDEX: tokens_tokenorder_label_id_6cc50218
CREATE INDEX "tokens_tokenorder_label_id_6cc50218" ON "tokens_tokenorder" ("label_id");

-- INDEX: tokens_tokenorder_token_id_055b0181
CREATE INDEX "tokens_tokenorder_token_id_055b0181" ON "tokens_tokenorder" ("token_id");

-- INDEX: tokens_transaction_token_id_68e094e8
CREATE INDEX "tokens_transaction_token_id_68e094e8" ON "tokens_transaction" ("token_id");

-- INDEX: tokens_userprofile_investor_id_8a87f68e
CREATE INDEX "tokens_userprofile_investor_id_8a87f68e" ON "tokens_userprofile" ("investor_id");

-- INDEX: tokens_userprofile_issuer_id_2b086804
CREATE INDEX "tokens_userprofile_issuer_id_2b086804" ON "tokens_userprofile" ("issuer_id");

-- INDEX: tokens_userprofile_label_id_744c41cd
CREATE INDEX "tokens_userprofile_label_id_744c41cd" ON "tokens_userprofile" ("label_id");
