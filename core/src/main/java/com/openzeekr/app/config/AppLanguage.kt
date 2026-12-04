package com.openzeekr.app.config

import android.app.Activity
import android.app.LocaleManager
import android.content.Context
import android.content.ContextWrapper
import android.content.res.Configuration
import android.content.res.Resources
import android.os.Build
import android.os.LocaleList
import java.util.Locale

/** App-local language choice. Android 13+ delegates persistence and recreation to the OS. */
object AppLanguage {
    const val SYSTEM = "system"
    const val THAI = "th"
    const val ENGLISH = "en"
    private const val PREFS = "z_more_language"
    private const val KEY = "language"

    fun selected(context: Context): String {
        if (Build.VERSION.SDK_INT >= 33) {
            val locales = context.getSystemService(LocaleManager::class.java).applicationLocales
            return if (locales.isEmpty) SYSTEM else locales[0].language
        }
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, SYSTEM) ?: SYSTEM
    }

    fun wrap(base: Context): Context {
        if (Build.VERSION.SDK_INT >= 33) return base
        val tag = base.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, SYSTEM) ?: SYSTEM
        val locales = localesFor(tag)
        Locale.setDefault(locales[0])
        val config = Configuration(base.resources.configuration).apply { setLocales(locales) }
        return base.createConfigurationContext(config)
    }

    @Suppress("DEPRECATION")
    fun apply(context: Context, language: String) {
        require(language in listOf(SYSTEM, THAI, ENGLISH))
        if (selected(context) == language) return
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY, language).apply()
        if (Build.VERSION.SDK_INT >= 33) {
            context.getSystemService(LocaleManager::class.java).applicationLocales =
                if (language == SYSTEM) LocaleList.getEmptyLocaleList() else LocaleList.forLanguageTags(language)
        } else {
            val locales = localesFor(language)
            Locale.setDefault(locales[0])
            val app = context.applicationContext
            val config = Configuration(app.resources.configuration).apply { setLocales(locales) }
            app.resources.updateConfiguration(config, app.resources.displayMetrics)
            var current: Context = context
            while (current is ContextWrapper && current !is Activity) {
                val next = current.baseContext
                if (next === current) break
                current = next
            }
            (current as? Activity)?.recreate()
        }
    }

    private fun localesFor(language: String): LocaleList =
        if (language == SYSTEM) Resources.getSystem().configuration.locales
        else LocaleList.forLanguageTags(language)
}
