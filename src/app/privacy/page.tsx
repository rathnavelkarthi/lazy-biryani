"use client";

import { Navbar } from "@/components/landing/Navbar";
import { Footer } from "@/components/landing/Footer";
import Link from "next/link";

export default function PrivacyPage() {
  return (
    <>
      <Navbar />
      <main className="bg-background min-h-screen pt-24 sm:pt-28 pb-16 px-4 sm:px-6">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="mb-8 border-b-4 border-[#333333] pb-6">
            <span className="text-xs font-black uppercase tracking-widest text-primary bg-primary-container/30 px-3 py-1 border border-black inline-block mb-3">
              Data Protection &amp; Security Compliance (DPDP Act, 2023)
            </span>
            <h1 className="font-[family-name:var(--font-plus-jakarta-sans)] text-3xl sm:text-4xl md:text-5xl font-black text-on-surface tracking-tighter">
              Privacy Policy
            </h1>
            <p className="text-on-surface-variant text-sm mt-2 font-medium">
              Operated by Lazy Biryani (KMK Enterprises) &middot; Last updated: October 2026
            </p>
          </div>

          {/* Policy Card */}
          <div className="bg-surface-container-lowest border-4 border-[#333333] brutalist-shadow p-6 sm:p-10 space-y-8 text-on-surface">
            
            <section className="space-y-3">
              <h2 className="text-xl font-black uppercase tracking-wide text-primary border-b-2 border-outline-variant pb-2">
                1. Information We Collect
              </h2>
              <p className="text-sm sm:text-base leading-relaxed text-on-surface-variant">
                When you create an account, place an order, or browse Lazy Biryani, we collect:
              </p>
              <ul className="list-disc pl-5 space-y-1.5 text-sm sm:text-base text-on-surface-variant">
                <li><strong className="text-on-surface">Personal Information:</strong> Full name, verified email address, phone number, and delivery street address with landmark and PIN code.</li>
                <li><strong className="text-on-surface">Order History:</strong> Meal kits purchased, quantities, billing amounts, order status, and transaction timestamps.</li>
                <li><strong className="text-on-surface">Device &amp; Geolocation Data:</strong> IP address and browser headers for security auditing. When you explicitly click &quot;Use my location&quot; at checkout, your device coordinates (latitude and longitude) are captured solely to reverse-geocode your address.</li>
              </ul>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-black uppercase tracking-wide text-primary border-b-2 border-outline-variant pb-2">
                2. How We Use Your Information
              </h2>
              <ul className="list-disc pl-5 space-y-1.5 text-sm sm:text-base text-on-surface-variant">
                <li>To cook, assemble, dispatch, and fulfill meal kit orders to your delivery address.</li>
                <li>To send transactional receipts, status updates, and support notifications.</li>
                <li>To prevent fraud, payment tampering, account takeover, and ensure platform security.</li>
              </ul>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-black uppercase tracking-wide text-primary border-b-2 border-outline-variant pb-2">
                3. Payment Security &amp; Financial Credentials
              </h2>
              <p className="text-sm sm:text-base leading-relaxed text-on-surface-variant">
                All online payments are processed through PCI-DSS Level 1 compliant bank checkout gateways (<strong className="text-on-surface">HDFC SmartGateway / Juspay Hypercheckout</strong>). <strong className="text-on-surface">Lazy Biryani and KMK Enterprises never ask for, collect, or store raw debit/credit card numbers, CVVs, expiry dates, net banking passwords, or UPI MPINs on our servers.</strong>
              </p>
              <div className="bg-primary-container/20 border-2 border-[#333333] p-4 text-xs text-on-surface-variant mt-2">
                <strong>Anti-Phishing Guarantee:</strong> Lazy Biryani staff will never contact you by phone, email, WhatsApp, or SMS requesting money transfers to personal UPI IDs or asking for account passwords or OTPs.
              </div>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-black uppercase tracking-wide text-primary border-b-2 border-outline-variant pb-2">
                4. Third-Party Data Disclosures &amp; Sub-Processors
              </h2>
              <p className="text-sm sm:text-base leading-relaxed text-on-surface-variant">
                We never sell, rent, or trade your personal data. We disclose information strictly to trusted sub-processors necessary for operations:
              </p>
              <ul className="list-disc pl-5 space-y-1.5 text-sm sm:text-base text-on-surface-variant">
                <li><strong className="text-on-surface">OpenStreetMap Foundation (Nominatim):</strong> When you use the &quot;Use my location&quot; delivery autofill, coordinates are sent via encrypted HTTPS to <code className="bg-surface-container px-1 py-0.5 border border-outline-variant">nominatim.openstreetmap.org/reverse</code> solely to identify your street and area name.</li>
                <li><strong className="text-on-surface">HDFC Bank / Juspay:</strong> Order amount, customer identifier, and order ID are passed securely for processing payments.</li>
                <li><strong className="text-on-surface">Supabase Inc.:</strong> Encrypted cloud database and authentication provider located in ISO 27001 / SOC 2 Type II compliant data centers.</li>
              </ul>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-black uppercase tracking-wide text-primary border-b-2 border-outline-variant pb-2">
                5. Data Retention &amp; User Rights (DPDP Act, 2023)
              </h2>
              <p className="text-sm sm:text-base leading-relaxed text-on-surface-variant">
                In compliance with India&apos;s Digital Personal Data Protection Act (DPDP Act, 2023):
              </p>
              <ul className="list-disc pl-5 space-y-1.5 text-sm sm:text-base text-on-surface-variant">
                <li><strong className="text-on-surface">Retention Period:</strong> Active account data is retained for the lifetime of your account. Order financial transaction logs are retained for 3 years to comply with statutory taxation and accounting obligations under Indian commercial laws, after which they are permanently anonymized or deleted.</li>
                <li><strong className="text-on-surface">Right to Access &amp; Correction:</strong> You may view or update your delivery information and account details directly in the app.</li>
                <li><strong className="text-on-surface">Right to Erasure / Account Deletion:</strong> You have the right to request deletion of your account and personal data. Send an email from your registered address to <a href="mailto:privacy@lazybriyani.com" className="text-primary font-bold underline">privacy@lazybriyani.com</a> with the subject &quot;Data Erasure Request&quot;. Deletion is processed within 7 business days.</li>
              </ul>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-black uppercase tracking-wide text-primary border-b-2 border-outline-variant pb-2">
                6. Grievance Redressal Officer
              </h2>
              <p className="text-sm sm:text-base leading-relaxed text-on-surface-variant">
                For questions, concerns, or grievances regarding your personal data or compliance with the DPDP Act 2023, you may contact our designated Grievance Officer:
              </p>
              <div className="bg-surface-container border-2 border-[#333333] p-4 text-xs sm:text-sm text-on-surface space-y-1 font-mono">
                <div><strong>Grievance Officer:</strong> Data Protection &amp; Customer Grievances Officer</div>
                <div><strong>Entity:</strong> Lazy Biryani (KMK Enterprises)</div>
                <div><strong>Address:</strong> KMK Enterprises, Chennai, Tamil Nadu, India</div>
                <div><strong>Email:</strong> <a href="mailto:grievance@lazybriyani.com" className="text-primary underline font-bold">grievance@lazybriyani.com</a></div>
                <div><strong>Acknowledgement SLA:</strong> Within 48 hours &middot; Resolution within 30 days</div>
              </div>
            </section>

            <div className="pt-4 border-t-2 border-outline-variant text-xs text-on-surface-variant flex justify-between items-center">
              <span>Read our <Link href="/terms" className="text-primary font-bold underline">Terms &amp; Conditions</Link></span>
              <span className="font-mono">KMK Enterprises &middot; DPDP Act 2023 Compliant</span>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </>
  );
}
