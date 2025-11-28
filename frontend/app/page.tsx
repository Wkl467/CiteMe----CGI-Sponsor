"use client";

import { useState } from "react";
import { RetroGrid } from "@/components/ui/retro-grid";
import { Textarea } from "@/components/ui/textarea";
import { Icon } from "@iconify/react";
import { GradedText } from "@/components/ui/graded-text";
import { useRouter } from "next/navigation";

export default function Home() {
    const router = useRouter();
    const [text, setText] = useState("");
    const [loading, setLoading] = useState(false);

   
    const BASE_URL = "https://82bc39d8-62ed-4f2b-a750-7742cdb88ec3.mock.pstmn.io";

    const handleSubmit = async () => {
        if (!text.trim()) return;

        setLoading(true);

        try {
            const response = await fetch(`${BASE_URL}/fact-check-jobs`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text })
            });

            const result = await response.json();

            const jobId = result?.data?.job_id;
            if (!jobId) {
                alert("API did not return a job_id. Check mock server.");
                setLoading(false);
                return;
            }

            
            router.push(`/result/${jobId}`);

        } catch (error) {
            console.error("Error creating job:", error);
            alert("Failed to create job. Check console/logs.");
        }

        setLoading(false);
    };

    return (
        <>
            <div className="relative h-[700px] w-full overflow-hidden">
                <RetroGrid className="absolute h-[750px]" />
                <div className="h-full flex items-center justify-center w-full">
                    <div className="text-center max-w-[800px] relative pb-[100px] m-5">
                        
                        <GradedText grade={100} className="text-6xl font-extrabold">
                            Cite Me
                        </GradedText>

                        <div className="text-lg my-5">
                            Input information and let our system evaluate its credibility using verified sources.
                        </div>

                        {/* TEXT AREA */}
                        <div className="my-5 absolute w-full h-auto transition-all">
                            <Textarea
                                placeholder="Type the information here to check the truth..."
                                value={text}
                                onChange={(e) => setText(e.target.value)}
                                className="overflow-y-auto placeholder:text-gray-500 transition-all min-h-20 max-h-[200px] h-auto w-full border-0 bg-gray-400/20 backdrop-blur-xs p-2 pl-4 resize-none focus:min-h-[200px] rounded-[20px]"
                            />

                            {/* SUBMIT BUTTON */}
                            <button
                                onClick={handleSubmit}
                                disabled={loading || text.trim().length === 0}
                                className="absolute bottom-0 right-0 m-1 rounded-full bg-green-400 h-10 w-10 flex items-center justify-center cursor-pointer hover:bg-green-500 transition text-white disabled:opacity-40 disabled:cursor-not-allowed"
                            >
                                {loading ? (
                                    <Icon icon="line-md:loading-twotone-loop" width="26" height="26" />
                                ) : (
                                    <Icon icon="lucide:check" width="24" height="24" />
                                )}
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <div className="relative h-[700px] w-full overflow-hidden bg-green-400"></div>
        </>
    );
}
