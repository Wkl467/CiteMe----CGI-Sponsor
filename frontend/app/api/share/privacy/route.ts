// POST /api/share/privacy
// Toggles privacy on an existing share. Only the original owner can change this.
// Setting is_private=true stores a hashed password; false clears it (public access).
import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";
import crypto from "crypto";

const supabase = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SECRET_KEY!
);

// One-way hash — the plain-text password is never stored
function hashPassword(password: string) {
  return crypto.createHash("sha256").update(password).digest("hex");
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { share_code, owner_uid, is_private, password } = body;

    if (!share_code || !owner_uid) {
      return NextResponse.json(
        { error: "share_code and owner_uid are required" },
        { status: 400 }
      );
    }

    if (is_private && !password) {
      return NextResponse.json(
        { error: "password is required when enabling privacy" },
        { status: 400 }
      );
    }

    // Fetch the existing row to verify ownership before allowing any change
    const { data: existing, error: fetchError } = await supabase
      .from("results_sharing")
      .select("share_id, share_code, owner_uid, password_hash, created_at")
      .eq("share_code", share_code)
      .order("created_at", { ascending: false })
      .limit(1)
      .maybeSingle();

    if (fetchError || !existing) {
      return NextResponse.json(
        { error: "Share not found" },
        { status: 404 }
      );
    }

    // Prevent non-owners from locking or unlocking someone else's share
    if (existing.owner_uid !== owner_uid) {
      return NextResponse.json(
        { error: "Not authorized" },
        { status: 403 }
      );
    }

    // null password_hash means the share is public; a hash means it requires a code
    const updateData = is_private
      ? { password_hash: hashPassword(password) }
      : { password_hash: null };

    console.log("share id", existing.share_id, "update data", updateData);
    
    const { data, error } = await supabase
      .from("results_sharing")
      .update(updateData)
      .eq("share_id", existing.share_id)
      .select()
      .maybeSingle();

    if (error || !data) {
      return NextResponse.json(
        { error: error?.message ?? "Failed to update share privacy" },
        { status: 500 }
      );
    }

    return NextResponse.json({ data });
  } catch (err: unknown) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Internal server error" },
      { status: 500 }
    );
  }
}