// https://docs.expo.dev/guides/customizing-metro/
const { getDefaultConfig } = require("expo/metro-config");

const config = getDefaultConfig(__dirname);

// MBFit karakterinin 3D modeli ve animasyonlari (assets/character) paket icine asset olarak girer.
config.resolver.assetExts.push("glb");

module.exports = config;
