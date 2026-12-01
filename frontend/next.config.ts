import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  webpack(config, { isServer, webpack }) {
    if (!isServer) {
      // Clerk's client provider imports shared SDK metadata from a module that also reads server keys.
      config.plugins.push(new webpack.DefinePlugin({ "process.env.CLERK_SECRET_KEY": "undefined" }));
    }
    return config;
  },
};

export default nextConfig;
