import 'package:flutter/material.dart';

/// DermaCare pastel palette: soft, calm, skin-care feel (sage, blush, lavender, peach on cream).
class Palette {
  static const cream = Color(0xFFFBF7F3);
  static const surface = Color(0xFFFFFFFF);
  static const sage = Color(0xFF8FB9A8);
  static const sageDeep = Color(0xFF4F7F6E);
  static const mint = Color(0xFFDCEFE6);
  static const blush = Color(0xFFF4CFCB);
  static const blushDeep = Color(0xFFB9645C);
  static const lavender = Color(0xFFE3DAF5);
  static const lavenderDeep = Color(0xFF7A65A8);
  static const peach = Color(0xFFFBE3CF);
  static const peachDeep = Color(0xFFAD6E33);
  static const ink = Color(0xFF3F3A44);
  static const inkSoft = Color(0xFF7B7482);
  static const line = Color(0xFFECE4DE);

  /// Soft page background.
  static const backgroundGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFFFDF4F1), Color(0xFFF6F1FB), Color(0xFFEFF7F2)],
  );
}

ThemeData buildTheme() {
  final scheme = ColorScheme.fromSeed(seedColor: Palette.sage, brightness: Brightness.light).copyWith(
    primary: Palette.sageDeep,
    onPrimary: Colors.white,
    primaryContainer: Palette.mint,
    onPrimaryContainer: Palette.ink,
    secondary: Palette.lavenderDeep,
    secondaryContainer: Palette.lavender,
    onSecondaryContainer: Palette.ink,
    tertiary: Palette.peachDeep,
    tertiaryContainer: Palette.peach,
    onTertiaryContainer: Palette.ink,
    error: Palette.blushDeep,
    errorContainer: Palette.blush,
    onErrorContainer: Palette.ink,
    surface: Palette.cream,
    onSurface: Palette.ink,
    onSurfaceVariant: Palette.inkSoft,
    surfaceContainerHighest: const Color(0xFFF3EEEA),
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
        backgroundColor: Palette.sageDeep,
        foregroundColor: Colors.white,
        disabledBackgroundColor: const Color(0xFFDCE6E1),
        disabledForegroundColor: Palette.inkSoft,
        minimumSize: const Size.fromHeight(54),
        shape: const StadiumBorder(),
        textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: Palette.sageDeep,
        minimumSize: const Size.fromHeight(48),
        side: const BorderSide(color: Palette.sage),
        shape: const StadiumBorder(),
        backgroundColor: Palette.surface,
      ),
    ),
    textButtonTheme: TextButtonThemeData(style: TextButton.styleFrom(foregroundColor: Palette.sageDeep)),
    chipTheme: ChipThemeData(
      backgroundColor: Palette.surface,
      selectedColor: Palette.mint,
      checkmarkColor: Palette.sageDeep,
      side: const BorderSide(color: Palette.line),
      shape: const StadiumBorder(),
      labelStyle: const TextStyle(color: Palette.ink, fontWeight: FontWeight.w500),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
    ),
    segmentedButtonTheme: SegmentedButtonThemeData(
      style: ButtonStyle(
        backgroundColor:
            WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? Palette.mint : Palette.surface),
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
          borderRadius: BorderRadius.circular(16), borderSide: const BorderSide(color: Palette.sage, width: 1.6)),
      labelStyle: const TextStyle(color: Palette.inkSoft),
    ),
    checkboxTheme: CheckboxThemeData(
      fillColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? Palette.sageDeep : null),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
    ),
    snackBarTheme: SnackBarThemeData(
      backgroundColor: Palette.ink,
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
    ),
    dividerTheme: const DividerThemeData(color: Palette.line),
    progressIndicatorTheme: const ProgressIndicatorThemeData(color: Palette.sageDeep),
    listTileTheme: const ListTileThemeData(iconColor: Palette.sageDeep),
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
        const Positioned(top: -70, right: -50, child: _Blob(color: Palette.blush, size: 220)),
        const Positioned(top: 260, left: -90, child: _Blob(color: Palette.lavender, size: 200)),
        const Positioned(bottom: -80, right: -40, child: _Blob(color: Palette.mint, size: 240)),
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
