const path = require("path");

module.exports = {
  mode: "development",
  entry: "./src/html/script.ts",
  output: {
    filename: "script.js",
    path: path.resolve(__dirname, "static"),
  },
  devtool: "inline-source-map",
  module: {
    rules: [
      {
        test: /\.ts$/,
        exclude: /node_modules/,
        use: {
          loader: "swc-loader",
          options: {
            sourceMaps: true,
            jsc: {
              parser: {
                syntax: "typescript",
              },
            },
          },
        },
      },
    ],
  },
  resolve: {
    extensions: [".ts", ".js"],
  },
};
