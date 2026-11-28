import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Campus Wars — Play. Compete. Conquer.",
  description: "The social gaming arena where friends and campuses compete."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
