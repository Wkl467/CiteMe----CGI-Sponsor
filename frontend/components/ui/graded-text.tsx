"use client"
import React from "react";
/**
 * GradedText
 *
 * Usage:
 * <GradedText grade={85} className="...">Label</GradedText>
 *
 * Props:
 * - grade: number (percentage score, default 100)
 * - color: 'auto' or explicit color key (green | blue | yellow | red | black)
 * - showUnderline: boolean (default true)
 * - Any other standard div attributes (id, data-*, aria-*, onClick, style, className, etc.) are forwarded to the root element.
 *
 * Behavior:
 * - When `color` is 'auto', the numeric grade is converted to a letter (A-F) and mapped to a color.
 * - The D grade maps to 'yellow' (orange has been removed from the mapping).
 */

export interface GradedTextProps extends React.HTMLAttributes<HTMLDivElement> {
    children?: React.ReactNode | string;
    grade?: number;
    color?: string;
    showUnderline?: boolean;
}

export function GradedText({ children, grade = 100, color = 'auto', showUnderline = true, className, ...rest }: GradedTextProps) {


    let resolvedColor = color;

        if (resolvedColor === 'auto') {
            // Convert a numeric percentage grade into a letter grade (A-F)
            const g = grade ?? 0;
            let letter: string;
            if (g >= 90) letter = 'A';
            else if (g >= 80) letter = 'B';
            else if (g >= 70) letter = 'C';
            else if (g >= 60) letter = 'D';
            else letter = 'F';

            switch (letter) {
                case 'A':
                    resolvedColor = 'green';
                    break;
                case 'B':
                    resolvedColor = 'blue';
                    break;
                case 'C':
                    resolvedColor = 'yellow';
                    break;
                case 'D':
                    // Orange removed; use yellow for D
                    resolvedColor = 'yellow';
                    break;
                case 'F':
                    resolvedColor = 'red';
                    break;
                default:
                    resolvedColor = 'black';
            }
        }

        // Map logical color names to Tailwind text color classes
        const colorClassMap: Record<string, string> = {
            green: 'text-green-500',
            blue: 'text-blue-500',
            yellow: 'text-orange-400',
            red: 'text-red-600',
            black: 'text-black'
        };

        const textColorClass = colorClassMap[resolvedColor] ?? 'text-black';
        const underlineClass = showUnderline ? 'underline' : '';

        return (
            <span className={`relative ${className ?? ''}`} {...rest}>
                <span className={[underlineClass, textColorClass].join(' ')}>
                    {children}
                </span>
                <sup className={`font-normal no-underline text-[0.3em] ${textColorClass}`} style={{verticalAlign: "super"}}>[{grade}]</sup>
            </span>
        );
    }
