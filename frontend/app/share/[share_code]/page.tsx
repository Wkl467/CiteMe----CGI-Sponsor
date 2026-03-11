"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { supabase } from "@/services/Link_Sharing/share_service";
import { RetroGrid } from "@/components/ui/retro-grid";
import { GradedText } from "@/components/ui/graded-text";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";

interface ShareResult {
  share_id: string;
  share_code: string;
  results: any;
  created_at: string;
  password_hash: string | null;
}

interface PageProps {
  params: { share_code: string };
}

export default function ShareResultPage({ params }: PageProps) {
  const { share_code } = params;
  const [result, setResult] = useState<ShareResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchSharedResult = async () => {
      try {
        const { data, error } = await supabase
          .from("results_sharing")
          .select("*")
          .eq("share_code", share_code)
          .single();

        if (error) {
          setError("Failed to fetch shared result.");
          setLoading(false);
          return;
        }

        setResult(data);
        setLoading(false);
      } catch (err) {
        console.error(err);
        setError("An unexpected error occurred.");
        setLoading(false);
      }
    };

    fetchSharedResult();
  }, [share_code]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen text-lg">
        Loading shared result...
      </div>
    );
  }

  if (error || !result) {
    return (
      <div className="flex items-center justify-center min-h-screen text-red-500">
        {error || "Shared result not found."}
      </div>
    );
  }

  const { results: resultData } = result;

  return (
    <div className="relative min-h-screen w-full">
      <RetroGrid className="absolute h-[750px]" />

      <div className="flex flex-col items-center justify-center min-h-screen z-10 p-6">
        <GradedText grade={100} showUnderline={false} className="text-5xl font-extrabold mb-6">
          Shared Result
        </GradedText>

        <div className="w-full max-w-3xl">
          <Textarea
            value={JSON.stringify(resultData, null, 2)}
            readOnly
            className={cn(
              "w-full min-h-[200px] max-h-[600px] p-4 border rounded-xl bg-gray-50 resize-none",
            )}
          />
        </div>

      </div>
    </div>
  );
}
