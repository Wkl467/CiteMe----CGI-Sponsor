"use client";

import * as React from "react";
import Link from "next/link";
import {
  NavigationMenu,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
  navigationMenuTriggerStyle,
} from "@/components/ui/navigation-menu";
import { GradedText } from "@/components/ui/graded-text";

export function NavigationMenuDemo() {
  return (
    <div className="w-full sticky top-0 z-50 bg-white/95 dark:bg-slate-950/95 backdrop-blur-md">
      <div className="max-w-7xl mx-auto flex items-center justify-between py-4 px-6">
        <Link href="/">
          <GradedText
            grade={100}
            showUnderline={true}
            className="text-2xl font-bold"
          >
            Cite Me
          </GradedText>
        </Link>

        <NavigationMenu viewport={false}>
          <NavigationMenuList className="flex-wrap">

            <NavigationMenuItem>
              <NavigationMenuLink
                asChild
                className={`${navigationMenuTriggerStyle()} font-semibold`}
              >
                <Link href="/">Home</Link>
              </NavigationMenuLink>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuLink
                asChild
                className={`${navigationMenuTriggerStyle()} font-semibold`}
              >
                <Link href="/docs/index.html" target="_blank">Docs</Link>
              </NavigationMenuLink>
            </NavigationMenuItem>
          </NavigationMenuList>
        </NavigationMenu>
      </div>
    </div>
  );
}