import type { Metadata } from "next";
import "./globals.css";
import { AppShell } from "@/components/AppShell";

export const metadata: Metadata = {
  title: "MedPrep NG — Nigerian Medical Exam Preparation Platform",
  description:
    "AI-powered medical exam preparation tailored for the MDCN Assessment Exam, Nigerian MBBS Professional Exams (2nd/3rd/Final MB), and Postgraduate Residency Primaries (NPMCN/WACS/WACP).",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-900 antialiased selection:bg-emerald-100 selection:text-emerald-900">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
