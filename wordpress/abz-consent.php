<?php
/**
 * aboutbuzz consent – obvestilo o piškotkih na WordPress straneh (WPCode, PHP, Run Everywhere)
 * ---------------------------------------------------------------------------------------------
 * 1) Na vseh javnih WordPress straneh prikaže isto obvestilo o piškotkih kot nova stran
 *    (consent.js + consent.css z aboutbuzz.com/assets/). Izbira velja za obe strani.
 * 2) Sledilne kode (Meta Pixel, PixelYourSite, OpenAI, LinkedIn, Google tag) spremeni v
 *    <script type="text/plain" data-abz-consent="…"> (all = marketing + statistics), da se NE zaženejo pred soglasjem.
 *    consent.js jih zažene šele, ko obiskovalec soglaša (marketing / statistics).
 * 3) Sledilne slike v <noscript> (delujejo tudi brez JavaScripta) odstrani.
 *
 * Ne spreminja: administracije, REST/AJAX, blagajne in plačil, WooCommerce skript.
 * IZKLOP: v WPCode snippet deaktiviraj – vse je takoj kot prej.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

if ( ! function_exists( 'abz_consent_skip' ) ) {

	function abz_consent_skip() {
		if ( is_admin() || wp_doing_ajax() || wp_doing_cron() ) { return true; }
		if ( defined( 'REST_REQUEST' ) && REST_REQUEST ) { return true; }
		if ( defined( 'XMLRPC_REQUEST' ) && XMLRPC_REQUEST ) { return true; }
		if ( isset( $_GET['bricks'] ) || isset( $_GET['wc-ajax'] ) ) { return true; } // urejevalnik Bricks, WooCommerce AJAX
		if ( function_exists( 'is_customize_preview' ) && is_customize_preview() ) { return true; }
		return false;
	}

	// Katere kode so sledilne (iskanje po vsebini ali naslovu skripte)
	function abz_consent_rules() {
		return array(
			// PixelYourSite sproži Meta IN Google Analytics, zato potrebuje obe soglasji
			'all'        => array( 'plugins/pixelyoursite', 'pysOptions' ),
			'marketing'  => array( 'connect.facebook.net', 'fbq(', 'bzrcdn.openai.com', 'oaiq(', '_linkedin_partner_id', 'snap.licdn.com',
				'mailchimp-woocommerce-pixel-tracking', 'mailchimp-for-woocommerce/blocks/build/pixel-tracking', 'chimpstatic.com' ),
			'statistics' => array( 'googletagmanager.com/gtag/js', "gtag('config'", 'gtag("config"' ),
		);
	}

	function abz_consent_filter_html( $html ) {
		if ( ! is_string( $html ) || stripos( $html, '<html' ) === false ) { return $html; } // ni HTML stran
		$rules = abz_consent_rules();

		$out = preg_replace_callback( '#<script\b([^>]*)>(.*?)</script>#is', function ( $m ) use ( $rules ) {
			$attrs = $m[1];
			if ( stripos( $attrs, 'data-abz-consent' ) !== false ) { return $m[0]; }
			if ( preg_match( '#\btype\s*=\s*["\']?(application/ld\+json|application/json|text/template|text/html|text/x-)#i', $attrs ) ) { return $m[0]; }
			foreach ( $rules as $cat => $needles ) {
				foreach ( $needles as $needle ) {
					if ( stripos( $m[0], $needle ) !== false ) {
						$attrs = preg_replace( '#\s(type|async|defer)(\s*=\s*(["\'])[^"\']*\3)?(?=[\s>/]|$)#i', '', $attrs );
						return '<script type="text/plain" data-abz-consent="' . $cat . '"' . $attrs . '>' . $m[2] . '</script>';
					}
				}
			}
			return $m[0];
		}, $html );
		if ( ! is_string( $out ) ) { return $html; } // varovalka: ob napaki pusti stran nespremenjeno

		$out2 = preg_replace( '#<noscript\b[^>]*>(?:(?!</noscript>).)*?(facebook\.com/tr|px\.ads\.linkedin\.com|googletagmanager\.com/ns)(?:(?!</noscript>).)*?</noscript>#is', '', $out );
		return is_string( $out2 ) ? $out2 : $out;
	}

	add_action( 'template_redirect', function () {
		if ( abz_consent_skip() ) { return; }
		ob_start( 'abz_consent_filter_html' );
	}, -10000 );

	add_action( 'wp_head', function () {
		if ( abz_consent_skip() ) { return; }
		$cfg = array(
			'privacyUrl' => 'https://aboutbuzz.com/wp-content/uploads/2026/04/Data-Processing-Notice.pdf',
			'analytics'  => array( 'ga4' => 'G-KPJKEQDSNS', 'metaPixel' => '2103811096786124' ),
			'consent'    => array( 'ownTags' => false, 'marketingLabel' => 'Meta, LinkedIn and OpenAI ad pixels' ),
		);
		echo '<script data-abz-consent-config>window.ABOUTBUZZ=Object.assign(window.ABOUTBUZZ||{},' . wp_json_encode( $cfg ) . ');</script>' . "\n";
		echo '<link rel="stylesheet" href="https://aboutbuzz.com/assets/css/consent.css?v=1">' . "\n";
		echo '<script defer src="https://aboutbuzz.com/assets/js/consent.js?v=2" data-abz-consent-loader></script>' . "\n";
	}, 1 );

	// Povezava »Cookie settings« na dnu vsake WordPress strani (ponovno odpre nastavitve)
	add_action( 'wp_footer', function () {
		if ( abz_consent_skip() ) { return; }
		echo '<p class="abz-cookie-link"><a href="#" data-cookie-settings>Cookie settings</a></p>';
	}, 99 );
}
