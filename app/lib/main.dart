import 'package:flutter/material.dart';

import 'api.dart';
import 'screens/home_screen.dart';
import 'screens/login_screen.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final api = await Api.load();
  runApp(StepQuestApp(api: api));
}

class StepQuestApp extends StatelessWidget {
  const StepQuestApp({super.key, required this.api});

  final Api api;

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<Color>(
      valueListenable: api.accent,
      builder: (_, accent, __) => MaterialApp(
        title: 'Step Quest',
        debugShowCheckedModeBanner: false,
        theme: _theme(accent),
        home: api.loggedIn ? HomeScreen(api: api) : LoginScreen(api: api),
      ),
    );
  }
}

const _cream = Color(0xFFFFF8EA);
const _outline = Color(0xFFEBDDBF);

ThemeData _theme(Color accent) {
  final colors = ColorScheme.fromSeed(
    seedColor: accent,
    surface: _cream,
  ).copyWith(
    secondaryContainer: const Color(0xFFD3EEFF),
    tertiaryContainer: const Color(0xFFFFE08A),
  );
  final base = ThemeData(colorScheme: colors, fontFamily: 'Nunito');
  final text = base.textTheme;
  final round = RoundedRectangleBorder(borderRadius: BorderRadius.circular(16));
  OutlineInputBorder border(Color color) => OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: BorderSide(color: color, width: 2),
      );

  return base.copyWith(
    scaffoldBackgroundColor: _cream,
    textTheme: text.copyWith(
      headlineLarge: text.headlineLarge?.copyWith(fontWeight: FontWeight.w900),
      headlineMedium:
          text.headlineMedium?.copyWith(fontWeight: FontWeight.w900),
      headlineSmall: text.headlineSmall?.copyWith(fontWeight: FontWeight.w900),
      titleLarge: text.titleLarge?.copyWith(fontWeight: FontWeight.w800),
      titleMedium: text.titleMedium?.copyWith(fontWeight: FontWeight.w800),
    ),
    appBarTheme: AppBarTheme(
      backgroundColor: _cream,
      surfaceTintColor: Colors.transparent,
      titleTextStyle: text.headlineSmall?.copyWith(
        fontFamily: 'Nunito',
        fontWeight: FontWeight.w900,
        color: colors.onSurface,
      ),
    ),
    cardTheme: CardThemeData(
      color: Colors.white,
      elevation: 0,
      margin: const EdgeInsets.symmetric(vertical: 4),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(24),
        side: const BorderSide(color: _outline, width: 2),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(64, 48),
        shape: round,
        textStyle: const TextStyle(
            fontFamily: 'Nunito', fontWeight: FontWeight.w800, fontSize: 16),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size(64, 48),
        shape: round,
        side: const BorderSide(color: _outline, width: 2),
        textStyle: const TextStyle(
            fontFamily: 'Nunito', fontWeight: FontWeight.w800, fontSize: 16),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      border: border(_outline),
      enabledBorder: border(_outline),
      focusedBorder: border(colors.primary),
    ),
    navigationBarTheme: NavigationBarThemeData(
      height: 72,
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      indicatorColor: colors.primaryContainer,
      labelTextStyle: const WidgetStatePropertyAll(
        TextStyle(
            fontFamily: 'Nunito', fontWeight: FontWeight.w800, fontSize: 12),
      ),
    ),
    snackBarTheme:
        SnackBarThemeData(behavior: SnackBarBehavior.floating, shape: round),
    bottomSheetTheme: const BottomSheetThemeData(
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
    ),
  );
}
