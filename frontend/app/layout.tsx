"use client"
import "./globals.css";
import * as React from "react"
import {NavigationMenuDemo} from "@/components/ui/nav";

export default function Home({
    children,
}: {
    children: React.ReactNode
}) {
    return (
    <html>
        <body>
            <NavigationMenuDemo/>
            <div>
                {children}
            </div>
        </body>
    </html>
    )
}

