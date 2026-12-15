import 'package:flutter/material.dart';

/// DermaCare pastel palette: light pink leads; baby blue, butter yellow and matcha green accompany.
class Palette {
  static const cream = Color(0xFFFFF8FA);
  static const surface = Color(0xFFFFFFFF);
  static const pink = Color(0xFFF9D2DF);
  static const pinkSoft = Color(0xFFFDE9F0);
  static const pinkDeep = Color(0xFFC45A80);
  static const babyBlue = Color(0xFFD5E8F8);
  static const blueDeep = Color(0xFF4C7BA3);
  static const butter = Color(0xFFFFEFBF);
  static const butterDeep = Color(0xFF94731A);
  static const matcha = Color(0xFFDDEBC8);
  static const matchaDeep = Color(0xFF5E7E3C);
  static const ink = Color(0xFF3D3441);
  static const inkSoft = Color(0xFF7E7282);
  static const line = Color(0xFFF4DEE6);

  /// Soft page background: blush at the top, fading through cream.
  static const backgroundGradient = LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: [Color(0xFFFCE4EC), Color(0xFFFFF6F8), Color(0xFFFFFBF2)],
  );
}

ThemeData buildTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: Palette.pinkDeep, brightness: Brightness.light).copyWith(
    primary: Palette.pinkDeep,
    onPrimary: Colors.white,
    primaryContainer: Palette.pinkSoft,
    onPrimaryContainer: Palette.ink,
    secondary: Palette.blueDeep,
    secondaryContainer: Palette.babyBlue,
    onSecondaryContainer: Palette.ink,
    tertiary: Palette.butterDeep,
    tertiaryContainer: Palette.butter,
    onTertiaryContainer: Palette.ink,
    error: const Color(0xFFB4464F),
    errorContainer: const Color(0xFFFADADD),
    onErrorContainer: Palette.ink,
    surface: Palette.cream,
    onSurface: Palette.ink,
    onSurfaceVariant: Palette.inkSoft,
    surfaceContainerHighest: Palette.pinkSoft,
    outline: Palette.line,
    outlineVariant: Palette.line,
  );
  final radius = BorderRadius.circular(20);
  final base = ThemeData(useMaterial3: true, colorScheme: scheme);
  final text = base.textTheme.apply(bodyColor: Palette.ink, displayColor: Palette.ink).copyWith(
        displaySmall: base.textTheme.displaySmall?.copyWith(fontWeight: FontWeight.w700, color: Palette.ink),
        headlineSmall: base.textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700, color: Palette.ink),
        titleLarge: base.textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700, color: Palette.ink),
        titleMedium: base.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w600, color: Palette.ink),
        titleSmall: base.textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w600, color: Palette.ink),
        bodySmall: base.textTheme.bodySmall?.copyWith(color: Palette.inkSoft, height: 1.35),
        bodyMedium: base.textTheme.bodyMedium?.copyWith(height: 1.4),
      );
  return base.copyWith(
    scaffoldBackgroundColor: Colors.transparent,
    textTheme: text,
    appBarTheme: AppBarTheme(
      backgroundColor: Colors.transparent,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      centerTitle: true,
      foregroundColor: Palette.ink,
      titleTextStyle: text.titleLarge?.copyWith(fontSize: 19),
    ),
    cardTheme: CardThemeData(
      color: Palette.surface,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: radius, side: const BorderSide(color: Palette.line)),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: Palette.pinkDeep,
        foregroundColor: Colors.white,
        disabledBackgroundColor: const Color(0xFFF3E1E7),
        disabledForegroundColor: Palette.inkSoft,
        minimumSize: const Size.fromHeight(54),
        shape: const StadiumBorder(),
        textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: Palette.pinkDeep,
        minimumSize: const Size.fromHeight(48),
        side: const BorderSide(color: Palette.pink, width: 1.4),
        shape: const StadiumBorder(),
        backgroundColor: Palette.surface,
      ),
    ),
    textButtonTheme: TextButtonThemeData(style: TextButton.styleFrom(foregroundColor: Palette.pinkDeep)),
    chipTheme: ChipThemeData(
      backgroundColor: Palette.surface,
      selectedColor: Palette.pink,
      checkmarkColor: Palette.pinkDeep,
      side: const BorderSide(color: Palette.line),
      shape: const StadiumBorder(),
      labelStyle: const TextStyle(color: Palette.ink, fontWeight: FontWeight.w500),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
    ),
    segmentedButtonTheme: SegmentedButtonThemeData(
      style: ButtonStyle(
        backgroundColor:
            WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? Palette.pink : Palette.surface),
        foregroundColor: WidgetStateProperty.all(Palette.ink),
        side: WidgetStateProperty.all(const BorderSide(color: Palette.line)),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Palette.surface,
      contentPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
      border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16), borderSide: const BorderSide(color: Palette.line)),
      enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16), borderSide: const BorderSide(color: Palette.line)),
      focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16), borderSide: const BorderSide(color: Palette.pinkDeep, width: 1.6)),
      labelStyle: const TextStyle(color: Palette.inkSoft),
    ),
    checkboxTheme: CheckboxThemeData(
      fillColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? Palette.pinkDeep : null),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
    ),
    snackBarTheme: SnackBarThemeData(
      backgroundColor: Palette.ink,
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
    ),
    dividerTheme: const DividerThemeData(color: Palette.line),
    progressIndicatorTheme: const ProgressIndicatorThemeData(color: Palette.pinkDeep),
    listTileTheme: const ListTileThemeData(iconColor: Palette.pinkDeep),
  );
}

/// Soft gradient + blurred pastel blobs behind every screen.
class PastelBackground extends StatelessWidget {
  const PastelBackground({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: const BoxDecoration(gradient: Palette.backgroundGradient),
      child: Stack(children: [
        const Positioned(top: -80, right: -60, child: _Blob(color: Palette.pink, size: 280)),
        const Positioned(top: 300, left: -100, child: _Blob(color: Palette.babyBlue, size: 220)),
        const Positioned(bottom: 120, right: -90, child: _Blob(color: Palette.butter, size: 200)),
        const Positioned(bottom: -90, left: -60, child: _Blob(color: Palette.matcha, size: 240)),
        Positioned.fill(child: child),
      ]),
    );
  }
}

class _Blob extends StatelessWidget {
  const _Blob({required this.color, required this.size});
  final Color color;
  final double size;

  @override
  Widget build(BuildContext context) => Container(
        width: size,
        height: size,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          gradient: RadialGradient(colors: [color.withValues(alpha: 0.75), color.withValues(alpha: 0.0)]),
        ),
      );
}
