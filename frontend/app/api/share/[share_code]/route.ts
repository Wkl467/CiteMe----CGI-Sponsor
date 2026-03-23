import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

const supabase = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SERVICE_ROLE_KEY!
);

export async function GET(
  req: NextRequest,
  { params }: { params: Promise<{ share_code: string }> }
) {
  const { share_code } = await params;

  if (!share_code) {
    return NextResponse.json(
      { error: "No share_code provided" },
      { status: 400 }
    );
  }

  try {
    const { data, error } = await supabase
      .from("results_sharing")
      .select("*")
      .eq("share_code", share_code)
      .single();

    if (error || !data) {
      return NextResponse.json(
        { error: "Share not found" },
        { status: 404 }
      );
    }

    return NextResponse.json({
      data,
      requiresPassword: !!data.password_hash,
    });
  } catch (err: any) {
    return NextResponse.json(
      { error: err.message || "Internal server error" },
      { status: 500 }
    );
  }
}