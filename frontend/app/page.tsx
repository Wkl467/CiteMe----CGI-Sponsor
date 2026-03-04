"use client";

import { RetroGrid } from "@/components/ui/retro-grid";
import { Textarea } from "@/components/ui/textarea";
import { Icon } from "@iconify/react";
import { GradedText } from "@/components/ui/graded-text";
import Link from "next/link";
import Image from "next/image";
import { cn } from "@/lib/utils";
import { Marquee } from "@/components/ui/marquee";
import { OrbitingCircles } from "@/components/ui/orbiting-circles";
import { useRouter } from "next/navigation";
import { useState } from "react";

const reviews = [
  {
    name: "Dr. Sarah Mitchell",
    username: "@drsarahmitchell",
    body: "Cite Me transformed my research workflow. The credibility scores help me quickly identify which sources need more investigation before citing them in my papers.",
    img: "https://avatar.vercel.sh/sarah",
  },
  {
    name: "Alex Rivera",
    username: "@alexnewsdesk",
    body: "As a journalist, fact-checking is crucial. This tool catches questionable claims I might have missed and provides clear evidence ratings for each assertion.",
    img: "https://avatar.vercel.sh/alex",
  },
  {
    name: "Emily Chen",
    username: "@emilychen_student",
    body: "Finally aced my essay! The detailed breakdown showing which parts of my argument were well-supported helped me strengthen my thesis significantly.",
    img: "https://avatar.vercel.sh/emily",
  },
  {
    name: "Prof. James Carter",
    username: "@profcarter_edu",
    body: "I recommend Cite Me to all my students. It teaches them to critically evaluate sources and understand the difference between opinion and verified fact.",
    img: "https://avatar.vercel.sh/james",
  },
  {
    name: "Maria Lopez",
    username: "@maria_factcheck",
    body: "The transparency is what sold me. For each claim, I can see exactly which sources support or contradict it, with clear explanations of the methodology.",
    img: "https://avatar.vercel.sh/maria",
  },
  {
    name: "David Wong",
    username: "@davidwong_writer",
    body: "My editor loves that I can now provide credibility scores alongside my articles. It adds an extra layer of trust and professionalism to my work.",
    img: "https://avatar.vercel.sh/david",
  },
];

const firstRow = reviews.slice(0, reviews.length / 2);
const secondRow = reviews.slice(reviews.length / 2);

const ReviewCard = ({
  img,
  name,
  username,
  body,
}: {
  img: string;
  name: string;
  username: string;
  body: string;
}) => {
  return (
    <figure
      className={cn(
        "relative h-full w-64 cursor-pointer overflow-hidden rounded-xl border p-4",
        "border-gray-950/10 bg-gray-950/1 hover:bg-gray-950/5",
        "dark:border-gray-50/10 dark:bg-gray-50/10 dark:hover:bg-gray-50/15"
      )}
    >
      <div className="flex flex-row items-center gap-2">
        <img className="rounded-full" width={32} height={32} alt="" src={img} />
        <div className="flex flex-col">
          <figcaption className="text-sm font-medium dark:text-white">
            {name}
          </figcaption>
          <p className="text-xs font-medium dark:text-white/40">
            {username}
          </p>
        </div>
      </div>
      <blockquote className="mt-2 text-sm">{body}</blockquote>
    </figure>
  );
};

export default function Home() {
    const router = useRouter();
    const [text, setText] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    // Check if the input is a URL
    const isUrl = text.trim().startsWith("https://") || text.trim().startsWith("http://");

    const handleSubmit = async () => {
        if (!text.trim()) {
            alert("Please enter some text to analyze.");
            return;
        }
        
        // If it's a URL, fetch content from crawler first
        if (isUrl) {
            setIsLoading(true);
            try {
                const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:7890";
                const response = await fetch(`${apiBaseUrl}/crawler`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({ url: text.trim() }),
                });

                if (!response.ok) {
                    throw new Error("Failed to fetch content from URL");
                }

                const data = await response.json();
                
                // Set the content from the response to textarea
                if (data.content) {
                    setText(data.content);
                    setIsLoading(false);
                    
                    // Continue with normal analysis after a brief delay
                    setTimeout(() => {
                        analyzeText(data.content);
                    }, 100);
                } else {
                    throw new Error("No content returned from URL");
                }
            } catch (error) {
                setIsLoading(false);
                alert("Failed to fetch content from URL. Please try again.");
                console.error(error);
            }
        } else {
            // Normal text analysis
            analyzeText(text);
        }
    };

    const analyzeText = (textToAnalyze: string) => {
        // Generate a unique ID for this analysis
        const rid = `${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;
        
        // Store the text in sessionStorage
        sessionStorage.setItem(`text-${rid}`, textToAnalyze);
        
        // Navigate to result page
        router.push(`/result/${rid}`);
    };

  return (
    <>
      <div
        id="top"
        className="relative min-h-[75vh] w-full overflow-hidden"
      >
        <RetroGrid className="absolute h-[750px]" />

        <div className="min-h-[75vh] flex items-center justify-center">
          <div className="text-center w-full max-w-[800px] relative m-5 mx-auto">
            <GradedText
              grade={100}
              showUnderline={false}
              className="text-7xl font-extrabold mb-8"
            >
              Cite Me
            </GradedText>

            <div className="text-lg my-5">
              Verify claims and check facts instantly. Analyze any text to
              assess the credibility of its assertions with AI-powered source
              verification.
            </div>

            <div className="relative mt-8 w-full transition-all">
                            <Textarea
                                value={text}
                                onChange={(e) => setText(e.target.value)}
                                disabled={isLoading}
                                placeholder="Paste any text, article, or a URL directly to verify its accuracy and get credibility scores..."
                                className={cn(
                                    "overflow-y-auto placeholder:text-gray-550 transition-all duration-300 w-full border border-black/25 shadow-md backdrop-blur-md p-3 pl-5 resize-none rounded-[18px]",
                                    isUrl 
                                        ? "min-h-12 max-h-12 h-12 bg-gray-300/30" // URL mode: single line, no expansion
                                        : "min-h-20 max-h-[200px] h-auto bg-gray-300/30 focus:min-h-[200px] focus:outline-none focus:ring-0 focus:border-black/20! ", // Normal mode: auto expand on focus
                                    isLoading && "bg-white/80 cursor-not-allowed" // Loading state: white background
                                )}
                            />


                            <button
                                onClick={handleSubmit}
                                onMouseDown={(e) => e.preventDefault()}
                                disabled={isLoading}
                                aria-label="Submit text for analysis"
                                className={cn(
                                    "absolute bottom-0 right-0 m-1 rounded-full h-10 w-10 flex items-center justify-center text-white shadow-lg transition-all duration-150 ease-out ",
                                    isLoading 
                                        ? "bg-gray-400 cursor-not-allowed" 
                                        : "bg-green-500 cursor-pointer hover:bg-green-600 hover:scale-105 active:scale-95 active:bg-green-500/60 active:shadow-inner active:translate-y-px"
                                )}
                            >
                                {isLoading ? (
                                    <Icon icon="lucide:loader-2" width="20" height="20" className="animate-spin" />
                                ) : (
                                    <Icon icon="lucide:arrow-right" width="20" height="20" />
                                )}
                            </button>
                        </div>
                    </div>
                </div>
            </div>

      <section className="w-full bg-green-400 py-16 h-[800px] flex items-center justify-center">
        <div className="max-w-7xl mx-auto flex items-center justify-between py-6 px-6">
          <div className="w-full md:w-1/2 flex justify-center">
            <Image
              src="/images/section1.png"
              alt="Fact checking illustration"
              width={500}
              height={350}
              className="rounded-2xl shadow-lg object-cover"
            />
          </div>

          <div className="w-full md:w-1/2 text-white">
            <h2 className="text-3xl font-bold mb-4">
              AI-Powered Fact Verification
            </h2>
            <p className="mb-6 leading-relaxed">
              Paste any text or claim you want to verify. Our advanced AI
              system automatically analyzes each statement, identifies key
              assertions, and cross-references them against trusted,
              authoritative sources to determine their accuracy.
            </p>
            <Link
              href="#top"
              className="inline-flex items-center px-6 py-2 rounded-full bg-white text-green-600 font-semibold hover:bg-gray-100 transition"
            >
              Try Now
            </Link>
          </div>
        </div>
      </section>

      <section className="w-full bg-white py-16 h-[800px] flex items-center justify-center">
        <div className="max-w-5xl mx-auto px-4 flex flex-col md:flex-row-reverse items-center gap-10">
          <div className="w-full md:w-1/2 flex justify-center">
            <Image
              src="/images/section2.png"
              alt="Citation and sources"
              width={500}
              height={350}
              className="rounded-2xl shadow-lg object-cover"
            />
          </div>

          <div className="w-full md:w-1/2 text-gray-900">
            <h2 className="text-3xl font-bold mb-4">
              Detailed Credibility Reports
            </h2>
            <p className="mb-6 leading-relaxed">
              Receive comprehensive analysis with credibility scores for every
              assertion. Each claim is graded from 0 to 100 based on supporting
              evidence, source reliability, and factual accuracy. Understand
              exactly why each statement receives its score with transparent
              explanations.
            </p>
            <Link
              href="#top"
              className="inline-flex items-center px-6 py-2 rounded-full bg-green-500 text-white font-semibold hover:bg-green-600 transition"
            >
              Try Now
            </Link>
          </div>
        </div>
      </section>

    </>
  );
}
