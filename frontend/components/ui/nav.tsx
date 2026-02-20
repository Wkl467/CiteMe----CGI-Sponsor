"use client";

import * as React from "react";
import Link from "next/link";
import { CircleCheckIcon, CircleHelpIcon, CircleIcon } from "lucide-react";
import {
  NavigationMenu,
  NavigationMenuContent,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
  NavigationMenuTrigger,
  navigationMenuTriggerStyle,
} from "@/components/ui/navigation-menu";
import { GradedText } from "@/components/ui/graded-text";

const components: {
  title: string;
  href: string;
  description: string;
}[] = [
  {
    title: "Alert Dialog",
    href: "/docs/primitives/alert-dialog",
    description:
      "A modal dialog that interrupts the user with important content and expects a response.",
  },
  {
    title: "Hover Card",
    href: "/docs/primitives/hover-card",
    description:
      "For sighted users to preview content available behind a link.",
  },
  {
    title: "Progress",
    href: "/docs/primitives/progress",
    description:
      "Displays an indicator showing the completion progress of a task, typically displayed as a progress bar.",
  },
  {
    title: "Scroll-area",
    href: "/docs/primitives/scroll-area",
    description: "Visually or semantically separates content.",
  },
  {
    title: "Tabs",
    href: "/docs/primitives/tabs",
    description:
      "A set of layered sections of content—known as tab panels—that are displayed one at a time.",
  },
  {
    title: "Tooltip",
    href: "/docs/primitives/tooltip",
    description:
      "A popup that displays information related to an element when the element receives keyboard focus or the mouse hovers over it.",
  },
];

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
              <NavigationMenuTrigger className="font-semibold [&>svg]:transition-transform [&>svg]:duration-200 data-[state=open]:[&>svg]:-rotate-90">
                Home
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="flex flex-col w-[320px] bg-background rounded-md border border-black/15 shadow-sm p-2">
                  <ListItem href="/docs" title="Introduction">
                    Re-usable components built using Radix UI and Tailwind CSS.
                  </ListItem>
                  <ListItem href="/docs/installation" title="Installation">
                    How to install dependencies and structure your app.
                  </ListItem>
                  <ListItem
                    href="/docs/primitives/typography"
                    title="Typography"
                  >
                    Styles for headings, paragraphs, lists...etc
                  </ListItem>
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuTrigger className="font-semibold [&>svg]:transition-transform [&>svg]:duration-200 data-[state=open]:[&>svg]:-rotate-90">
                Components
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="flex flex-col w-[280px] bg-background rounded-md shadow-sm border border-black/15 p-2 gap-1">
                  {components.map((component) => (
                    <ListItem
                      key={component.title}
                      title={component.title}
                      href={component.href}
                    >
                      {component.description}
                    </ListItem>
                  ))}
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuLink
                asChild
                className={`${navigationMenuTriggerStyle()} font-semibold`}
              >
                <Link href="/docs">Docs</Link>
              </NavigationMenuLink>
            </NavigationMenuItem>

            <NavigationMenuItem className="hidden md:block">
              <NavigationMenuTrigger className="font-semibold [&>svg]:transition-transform [&>svg]:duration-200 data-[state=open]:[&>svg]:-rotate-90">
                List
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="flex flex-col w-[280px] bg-background rounded-md shadow-sm border border-black/15 p-2 gap-1">
                  <li>
                    <NavigationMenuLink asChild>
                      <Link href="#">
                        <div className="text-sm font-medium">Components</div>
                        <div className="text-muted-foreground text-sm font-medium mt-1">
                          Browse all components in the library.
                        </div>
                      </Link>
                    </NavigationMenuLink>
                    <NavigationMenuLink asChild>
                      <Link href="#">
                        <div className="text-sm font-medium">Documentation</div>
                        <div className="text-muted-foreground text-sm font-medium">
                          Learn how to use the library.
                        </div>
                      </Link>
                    </NavigationMenuLink>
                    <NavigationMenuLink asChild>
                      <Link href="#">
                        <div className="text-sm font-medium">Blog</div>
                        <div className="text-muted-foreground text-sm font-medium">
                          Read our latest blog posts.
                        </div>
                      </Link>
                    </NavigationMenuLink>
                  </li>
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem className="hidden md:block">
              <NavigationMenuTrigger className="font-semibold [&>svg]:transition-transform [&>svg]:duration-200 data-[state=open]:[&>svg]:-rotate-90">
                Simple
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="flex flex-col w-[280px] bg-background rounded-md shadow-sm border border-black/15 p-2 gap-1">
                  <li>
                    <NavigationMenuLink asChild>
                      <Link href="#">
                        <div className="text-sm font-medium">Components</div>
                      </Link>
                    </NavigationMenuLink>
                    <NavigationMenuLink asChild>
                      <Link href="#">
                        <div className="text-sm font-medium">Documentation</div>
                      </Link>
                    </NavigationMenuLink>
                    <NavigationMenuLink asChild>
                      <Link href="#">
                        <div className="text-sm font-medium">Blocks</div>
                      </Link>
                    </NavigationMenuLink>
                  </li>
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem className="hidden md:block">
              <NavigationMenuTrigger className="font-semibold [&>svg]:transition-transform [&>svg]:duration-200 data-[state=open]:[&>svg]:-rotate-90">
                With Icon
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="flex flex-col w-[240px] bg-background rounded-md shadow-sm border border-black/15 p-2 gap-1">
                  <li>
                    <NavigationMenuLink
                      href="#"
                      className="flex flex-row items-center gap-2 px-3 py-2 rounded-md hover:bg-green-400 hover:text-slate-900 transition-colors"
                    >
                      <CircleHelpIcon className="size-4" />
                      <span className="text-sm font-medium">Backlog</span>
                    </NavigationMenuLink>
                  </li>
                  <li>
                    <NavigationMenuLink
                      href="#"
                      className="flex flex-row items-center gap-2 px-3 py-2 rounded-md hover:bg-green-400 hover:text-slate-900 transition-colors"
                    >
                      <CircleIcon className="size-4" />
                      <span className="text-sm font-medium">To Do</span>
                    </NavigationMenuLink>
                  </li>
                  <li>
                    <NavigationMenuLink
                      href="#"
                      className="flex flex-row items-center gap-2 px-3 py-2 rounded-md hover:bg-green-400 hover:text-slate-900 transition-colors"
                    >
                      <CircleCheckIcon className="size-4" />
                      <span className="text-sm font-medium">Done</span>
                    </NavigationMenuLink>
                  </li>
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>
          </NavigationMenuList>
        </NavigationMenu>
      </div>
    </div>
  );
}

function ListItem({
  title,
  children,
  href,
  ...props
}: React.ComponentPropsWithoutRef<"li"> & { href: string }) {
  return (
    <li {...props}>
      <NavigationMenuLink asChild>
        <Link
          href={href}
          className="block rounded-md px-3 py-2 hover:bg-accent/50 transition-colors duration-150"
        >
          <div className="text-sm font-medium tracking-tight text-slate-900">
            {title}
          </div>
          {children && (
            <p className="text-slate-700 text-sm font-normal leading-snug mt-1">
              {children}
            </p>
          )}
        </Link>
      </NavigationMenuLink>
    </li>
  );
}
