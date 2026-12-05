const path = require("path");

module.exports = {
  mode: "production",
  entry: "./src/html/script.ts",
  output: {
    filename: "script.js",
    path: path.resolve(__dirname, "static"),
    clean: false,
  },
  devtool: false,
  module: {
    rules: [
      {
        test: /\.ts$/,
        exclude: /node_modules/,
        use: {
          loader: "swc-loader",
          options: {
            sourceMaps: false,
            jsc: {
              parser: {
                syntax: "typescript",
              },
              target: "es2022",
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