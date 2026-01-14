import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Resume Screener",
  description: "Advanced AI-powered resume screening and matching system",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased font-sans bg-dark-bg text-dark-text-primary min-h-screen">
        <div className="flex min-h-screen overflow-hidden">
          {children}
        </div>
      </body>
    </html>
  );
}
