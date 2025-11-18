import { RetroGrid } from "@/components/ui/retro-grid";
import { Textarea } from "@/components/ui/textarea";
import { Icon } from "@iconify/react";
import { GradedText } from "@/components/ui/graded-text";
import Link from "next/link";
import Image from "next/image";
import { randomUUID } from "crypto";
import { cn } from "@/lib/utils";
import { Marquee } from "@/components/ui/marquee";

const reviews = [
    {
        name: "Sarah Chen",
        username: "@sarahc_phd",
        body: "As a researcher, I need to verify sources constantly. Cite Me has saved me hours every week and improved my work quality significantly.",
        img: "https://avatar.vercel.sh/sarah",
    },
    {
        name: "Marcus Johnson",
        username: "@marcusj",
        body: "Finally! A tool that helps me fact-check news articles before sharing them. No more awkward moments spreading misinformation.",
        img: "https://avatar.vercel.sh/marcus",
    },
    {
        name: "Emily Watson",
        username: "@emilywrites",
        body: "Game-changer for journalism students. The source verification is incredibly accurate and the interface is so intuitive.",
        img: "https://avatar.vercel.sh/emily",
    },
    {
        name: "David Lee",
        username: "@davidlee_edu",
        body: "I use Cite Me to teach my students critical thinking. It shows them exactly how to evaluate information credibility.",
        img: "https://avatar.vercel.sh/david",
    },
    {
        name: "Jessica Martinez",
        username: "@jess_investigates",
        body: "The confidence scores are spot-on. I've tested it against my own research and it's remarkably accurate at identifying weak claims.",
        img: "https://avatar.vercel.sh/jessica",
    },
    {
        name: "Tom Anderson",
        username: "@tom_blogger",
        body: "Best investment for content creators. My readers trust me more because every claim I make is backed by verified sources.",
        img: "https://avatar.vercel.sh/tom",
    },
]

const firstRow = reviews.slice(0, reviews.length / 2)
const secondRow = reviews.slice(reviews.length / 2)

const ReviewCard = ({
    img,
    name,
    username,
    body,
}: {
    img: string
    name: string
    username: string
    body: string
}) => {
    return (
        <figure
            className={cn(
                "relative h-full w-64 cursor-pointer overflow-hidden rounded-xl border p-4",
                // light styles
                "border-gray-950/10 bg-gray-950/1 hover:bg-gray-950/5",
                // dark styles
                "dark:border-gray-50/10 dark:bg-gray-50/10 dark:hover:bg-gray-50/15"
            )}
        >
            <div className="flex flex-row items-center gap-2">
                <img  className="rounded-full" width={32} height={32} alt="" src={img} />
                <div className="flex flex-col">
                    <figcaption className="text-sm font-medium dark:text-white">
                        {name}
                    </figcaption>
                    <p className="text-xs font-medium dark:text-white/40">{username}</p>
                </div>
            </div>
            <blockquote className="mt-2 text-sm">{body}</blockquote>
        </figure>
    )
}
export default function Home() {
    const resultLink = `/result/${randomUUID()}`;
    return (
        <>
            {/* Hero Section */}
            <div id="top" className="relative h-[700px] w-full overflow-hidden">
                <RetroGrid className='absolute h-[750px]' />
                <div className="h-full flex items-center justify-center w-full">
                    <div className="text-center max-w-[800px] relative pb-[100px] m-5">
                        <GradedText grade={100} className="text-6xl font-extrabold">
                            Cite Me
                        </GradedText>
                        <div className="text-lg my-5">
                            Fight misinformation with confidence. Verify claims instantly using credible, research-backed sources.
                        </div>

                        <div className="my-5 absolute w-full h-auto transition-all">
                            <Textarea
                                placeholder="Type the information here to check the truth..."
                                className="overflow-y-auto placeholder:text-gray-500 transition-all min-h-20 max-h-[200px] h-auto w-full border-0 bg-gray-400/20 backdrop-blur-xs p-2 pl-4 resize-none focus:min-h-[200px] rounded-[20px]"
                            />

                            <Link
                                href={resultLink}
                                className="absolute bottom-0 right-0 m-1 rounded-full bg-green-400 h-10 w-10 flex items-center justify-center cursor-pointer hover:bg-green-500 transition text-white hover:rotate-360"
                            >
                                <Icon icon="lucide:check" width="24" height="24" />
                            </Link>
                        </div>
                    </div>
                </div>
            </div>

            {/* Section 1: Verify Claims Instantly */}
            <section className="w-full bg-green-400 py-16 h-[800px] flex items-center justify-center">
                <div className="max-w-5xl mx-auto px-4 flex flex-col md:flex-row items-center gap-10">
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
                            Verify Claims Instantly
                        </h2>
                        <p className="mb-6 leading-relaxed">
                            Simply search a claim or topic, and our system connects you with reliable references — including expert organizations, well-established news outlets, and research-based sources. We filter out questionable content so you don&apos;t have to.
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

            {/* Section 2: Credibility Scoring */}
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
                            Get Confidence Scores
                        </h2>
                        <p className="mb-6 leading-relaxed">
                            Every claim deserves careful verification. Our advanced analysis examines each assertion in your text and provides a confidence score based on reliable sources. See exactly which statements are well-supported and which need more evidence.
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

            {/* Section 3: Make Informed Decisions */}
            <section className="w-full bg-green-400 py-16 h-[800px] flex items-center justify-center">
                <div className="max-w-5xl mx-auto px-4 flex flex-col md:flex-row items-center gap-10">
                    <div className="w-full md:w-1/2 flex justify-center">
                        <Image
                            src="/images/section3.png"
                            alt="Study with confidence"
                            width={500}
                            height={350}
                            className="rounded-2xl shadow-lg object-cover"
                        />
                    </div>
                    <div className="w-full md:w-1/2 text-white">
                        <h2 className="text-3xl font-bold mb-4">
                            Make Informed Decisions
                        </h2>
                        <p className="mb-6 leading-relaxed">
                            In a world where misinformation spreads fast, making informed choices is more important than ever. Cite Me empowers you to check the truth behind what you see online, ensuring the information you share is accurate and trustworthy.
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

            {/* User Testimonials */}
            <section className="w-full bg-white py-16 h-[800px] flex items-center justify-center">
                <div className="max-w-5xl mx-auto px-4 flex flex-col md:flex-row-reverse items-center gap-10">
                    <div className="w-full h-full relative">

                        <h2 className="text-3xl font-bold mb-4 text-center text-gray-900">
                            What Our Users Say
                        </h2>
                        <div className="relative flex w-full flex-col items-center justify-center overflow-hidden ">

                            <Marquee pauseOnHover className="[--duration:20s] my-2">
                                {firstRow.map((review) => (
                                    <ReviewCard key={review.username} {...review} />
                                ))}
                            </Marquee>
                            <Marquee reverse pauseOnHover className="[--duration:20s]">
                                {secondRow.map((review) => (
                                    <ReviewCard key={review.username} {...review} />
                                ))}
                            </Marquee>
                            <div className="from-background pointer-events-none absolute inset-y-0 left-0 w-1/4 bg-linear-to-r [--background:white]"></div>
                            <div className="from-background pointer-events-none absolute inset-y-0 right-0 w-1/4 bg-linear-to-l [--background:white]"></div>

                            <Link
                                href="#top"
                                className="inline-flex items-center px-6 py-2 rounded-full bg-green-500 text-white font-semibold hover:bg-green-600 transition my-6"
                            >
                                Try Now
                            </Link>
                        </div>
                    </div>
                </div>
            </section>
        </>
    );
}