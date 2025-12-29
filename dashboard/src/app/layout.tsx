import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
    title: "X-Ray Dashboard",
    description: "Debug multi-step algorithmic systems",
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en">
            <body>{children}</body>
        </html>
    );
}
