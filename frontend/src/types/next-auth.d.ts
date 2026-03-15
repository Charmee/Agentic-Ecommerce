import type { DefaultSession } from "next-auth";

declare module "next-auth" {
  interface User {
    user_id?: number;
  }
  interface Session {
    user: {
      user_id?: number;
    } & DefaultSession["user"];
  }
}

declare module "next-auth/jwt" {
  interface JWT {
    user_id?: number;
  }
}
