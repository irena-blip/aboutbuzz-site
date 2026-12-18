<?php
/**
 * aboutbuzz – javni seznam video ocen (za new.aboutbuzz.com)
 * ------------------------------------------------------------------
 * Vstavi v: WPCode → Add Snippet → PHP Snippet → Auto Insert → Run Everywhere.
 *
 * Doda NOVO pot (obstoječih ne spreminja):
 *   GET https://aboutbuzz.com/wp-json/aboutbuzz-public/v1/stories?per_page=60&page=1
 *
 * - samo BRANJE, nič ne zapisuje
 * - samo objavljene "stories" z approval = 1 (enako kot stran /video-reviews/)
 * - NE vrača imen, e-mailov ali drugih osebnih podatkov testerjev
 * - v2: polja ACF (watermark_video, product_source, category, jezik, vote_count, rating)
 * - rezultat se hrani v predpomnilniku 10 minut
 */

if ( ! defined( 'ABSPATH' ) ) { exit; }

add_action( 'rest_api_init', function () {
	register_rest_route( 'aboutbuzz-public/v1', '/stories', array(
		'methods'             => 'GET',
		'permission_callback' => '__return_true',
		'callback'            => 'abz_public_stories',
		'args'                => array(
			'per_page' => array( 'default' => 60, 'sanitize_callback' => 'absint' ),
			'page'     => array( 'default' => 1,  'sanitize_callback' => 'absint' ),
		),
	) );
} );

/** Prva neprazna vrednost iz seznama možnih meta ključev. */
function abz_pub_meta( $id, $keys ) {
	foreach ( $keys as $k ) {
		$v = get_post_meta( $id, $k, true );
		if ( $v !== '' && $v !== null && $v !== false && $v !== array() ) { return $v; }
	}
	return '';
}

/** Meta vrednost (URL, ID priponke ali ACF polje) → URL. */
function abz_pub_url( $v ) {
	if ( is_numeric( $v ) ) { return (string) wp_get_attachment_url( (int) $v ); }
	if ( is_array( $v ) )   { return isset( $v['url'] ) ? esc_url_raw( $v['url'] ) : ''; }
	return esc_url_raw( (string) $v );
}

/** Ime prvega izraza iz taksonomije, katere ime vsebuje $needle. */
function abz_pub_term( $id, $needles ) {
	foreach ( get_object_taxonomies( 'stories' ) as $tax ) {
		foreach ( (array) $needles as $needle ) {
			if ( stripos( $tax, $needle ) === false ) { continue; }
			$t = get_the_terms( $id, $tax );
			if ( $t && ! is_wp_error( $t ) ) { return html_entity_decode( $t[0]->name ); }
		}
	}
	return '';
}

/** ACF Select/Checkbox → berljiva oznaka (label), ne interni ključ. */
function abz_pub_acf_label( $id, $name ) {
	if ( ! function_exists( 'get_field_object' ) ) { return ''; }
	$o = get_field_object( $name, $id, false );
	if ( ! $o || ! isset( $o['value'] ) || $o['value'] === '' || $o['value'] === null ) { return ''; }
	$choices = isset( $o['choices'] ) && is_array( $o['choices'] ) ? $o['choices'] : array();
	$vals = is_array( $o['value'] ) ? $o['value'] : array( $o['value'] );
	$labels = array();
	foreach ( $vals as $v ) {
		if ( is_array( $v ) ) { $v = isset( $v['label'] ) ? $v['label'] : reset( $v ); }
		$labels[] = isset( $choices[ $v ] ) ? $choices[ $v ] : $v;
	}
	return implode( ', ', array_filter( array_map( 'strval', $labels ) ) );
}

/**
 * Transkript (AI): vrne ga SAMO, če je v WordPressu obkljukano "Potrjeno za objavo".
 * Poišče meta polja z "transcri" v imenu: polje za potrditev (approved/potrj/confirm/publish)
 * in polje z besedilom (najdaljše besedilo; preskoči model, status, datum).
 */
function abz_pub_transcript( $id ) {
	$all = get_post_meta( $id );
	if ( ! is_array( $all ) ) { return ''; }
	$approved = null; $best = '';
	foreach ( $all as $k => $vals ) {
		if ( ! preg_match( '/transcri/i', $k ) || empty( $vals ) ) { continue; }
		$v = maybe_unserialize( $vals[0] );
		if ( preg_match( '/approv|potrj|confirm|publish|objav/i', $k ) ) {
			$approved = ( $v === true || $v === 1 || $v === '1' || $v === 'yes' || $v === 'true' || $v === 'on' );
			continue;
		}
		if ( preg_match( '/model|status|date|created|time|lang|_at$/i', $k ) ) { continue; }
		if ( is_string( $v ) ) {
			$j = json_decode( $v, true );
			if ( is_array( $j ) ) { $v = $j; }
		}
		if ( is_array( $v ) ) {
			if ( isset( $v['approved'] ) && $approved === null ) { $approved = ! empty( $v['approved'] ); }
			if ( isset( $v['text'] ) && is_string( $v['text'] ) ) { $v = $v['text']; }
			elseif ( isset( $v['transcript'] ) && is_string( $v['transcript'] ) ) { $v = $v['transcript']; }
			elseif ( isset( $v['segments'] ) && is_array( $v['segments'] ) ) {
				$v = implode( ' ', array_filter( array_map( function ( $seg ) { return is_array( $seg ) && isset( $seg['text'] ) ? trim( $seg['text'] ) : ''; }, $v['segments'] ) ) );
			} else { $v = ''; }
		}
		if ( is_string( $v ) && mb_strlen( trim( $v ) ) > mb_strlen( $best ) ) { $best = trim( $v ); }
	}
	// Brez potrditve ni objave. Kratki nizi (npr. "1", ime modela) niso transkript.
	if ( $approved !== true || mb_strlen( $best ) < 20 ) { return ''; }
	return $best;
}

function abz_pub_text( $s, $max = 600 ) {
	$s = trim( html_entity_decode( wp_strip_all_tags( (string) $s ), ENT_QUOTES, 'UTF-8' ) );
	return mb_strlen( $s ) > $max ? mb_substr( $s, 0, $max - 1 ) . '…' : $s;
}

function abz_public_stories( WP_REST_Request $req ) {
	$per  = min( 100, max( 1, (int) $req['per_page'] ) );
	$page = max( 1, (int) $req['page'] );
	$key  = 'abz_pub_stories_v3_' . $per . '_' . $page;

	$cached = get_transient( $key );
	if ( false !== $cached ) { return rest_ensure_response( $cached ); }

	$q = new WP_Query( array(
		'post_type'           => 'stories',
		'post_status'         => 'publish',
		'meta_query'          => array( array( 'key' => 'approval', 'value' => '1' ) ),
		'posts_per_page'      => $per,
		'paged'               => $page,
		'orderby'             => 'date',
		'order'               => 'DESC',
		'ignore_sticky_posts' => true,
	) );

	$lang_map = array( 'Slovenščina' => 'Slovenian', 'slovenscina' => 'Slovenian', 'slovenian' => 'Slovenian', 'Angleščina' => 'English', 'anglescina' => 'English', 'english' => 'English', 'Ruščina' => 'Russian', 'ruscina' => 'Russian', 'Nemščina' => 'German', 'nemscina' => 'German', 'latvian' => 'Latvian', 'turkish' => 'Turkish' );
	$out = array();

	foreach ( $q->posts as $p ) {
		$id = $p->ID;

		// Video: najprej različica z VODNIM ŽIGOM (ACF watermark_video), šele nato izvirnik (ACF video).
		$video = abz_pub_url( abz_pub_meta( $id, array( 'watermark_video', 'watermarked_video' ) ) );
		$watermarked = (bool) $video;
		if ( ! $video ) { $video = abz_pub_url( abz_pub_meta( $id, array( 'video', 'video_url', 'video_file' ) ) ); }

		$poster = get_the_post_thumbnail_url( $id, 'large' );
		if ( ! $poster ) { $poster = abz_pub_url( abz_pub_meta( $id, array( 'screenshot', 'thumbnail', 'poster' ) ) ); }

		// Značka (EU registrirani): iz ACF product_source.
		$source = abz_pub_acf_label( $id, 'product_source' );
		if ( ! $source ) { $source = (string) abz_pub_meta( $id, array( 'product_source' ) ); }
		$is_tester = (bool) preg_match( '/tester|test|brand|provided|seed|gift|free|zastonj|brezpla|podar/i', $source );
		$badge = $is_tester ? 'Authentic Verified Tester' : 'Authentic Verified Purchase';

		$lang = abz_pub_acf_label( $id, 'jezik' );
		if ( ! $lang ) { $lang = abz_pub_term( $id, array( 'jezik', 'lang' ) ); }
		if ( isset( $lang_map[ $lang ] ) ) { $lang = $lang_map[ $lang ]; }

		$brand = abz_pub_term( $id, array( 'brand' ) );
		if ( ! $brand ) { $brand = (string) abz_pub_meta( $id, array( 'brand' ) ); }
		if ( $brand === '0' ) { $brand = ''; }

		$category = abz_pub_acf_label( $id, 'category' );
		if ( ! $category ) { $category = abz_pub_term( $id, array( 'categor', 'kategorij' ) ); }

		$text = abz_pub_meta( $id, array( 'short_description', 'story' ) );
		$transcript = abz_pub_transcript( $id );
		if ( ! $text ) { $text = $p->post_excerpt; }

		$rating = (float) abz_pub_meta( $id, array( 'rating' ) );

		$out[] = array(
			'id'         => $id,
			'badge'      => $badge,
			'category'   => abz_pub_text( $category, 80 ),
			'lang'       => abz_pub_text( $lang, 40 ),
			'rating'     => ( $rating >= 1 && $rating <= 5 ) ? round( $rating * 2 ) / 2 : 5,
			'useful'     => (int) abz_pub_meta( $id, array( 'vote_count' ) ),
			'transcript' => abz_pub_text( $transcript, 6000 ),
			'source'     => abz_pub_text( $source, 60 ),
			'watermarked'=> $watermarked,
			'brand'      => abz_pub_text( $brand, 120 ),
			'text'       => abz_pub_text( $text ),
			'video'      => $video,
			'poster'     => $poster ? $poster : '',
			'date'       => get_the_date( 'c', $p ),
		);
	}

	$data = array( 'total' => (int) $q->found_posts, 'page' => $page, 'reviews' => $out );
	set_transient( $key, $data, 10 * MINUTE_IN_SECONDS );
	return rest_ensure_response( $data );
}

/* =====================================================================
 * KONTAKTNI OBRAZEC in "CHECK YOUR BRAND" → Gravity Forms (obrazec 3)
 * POST https://aboutbuzz.com/wp-json/aboutbuzz-public/v1/contact
 * Telo (JSON): name, company, email, message, website (past za robote)
 * Vnos se shrani v Forms → Entries in sproži običajna e-mail obvestila.
 * Gravity Forms REST API za to NI potreben.
 * ===================================================================== */

add_action( 'rest_api_init', function () {
	register_rest_route( 'aboutbuzz-public/v1', '/contact', array(
		'methods'             => 'POST',
		'permission_callback' => '__return_true',
		'callback'            => 'abz_public_contact',
	) );
} );

function abz_public_contact( WP_REST_Request $req ) {
	$form_id = 3;
	$fields  = array( 'name' => 'input_4', 'company' => 'input_8', 'email' => 'input_1', 'message' => 'input_6' );

	// Past za robote: človek tega polja ne vidi.
	if ( trim( (string) $req->get_param( 'website' ) ) !== '' ) {
		return new WP_REST_Response( array( 'is_valid' => true ), 200 );
	}

	// Največ 5 sporočil v 10 minutah z istega naslova IP.
	$ip_key = 'abz_contact_' . md5( isset( $_SERVER['REMOTE_ADDR'] ) ? $_SERVER['REMOTE_ADDR'] : '' );
	$count  = (int) get_transient( $ip_key );
	if ( $count >= 5 ) {
		return new WP_REST_Response( array( 'is_valid' => false, 'code' => 'rate_limited' ), 429 );
	}

	$name    = sanitize_text_field( (string) $req->get_param( 'name' ) );
	$company = sanitize_text_field( (string) $req->get_param( 'company' ) );
	$email   = sanitize_email( (string) $req->get_param( 'email' ) );
	$message = sanitize_textarea_field( (string) $req->get_param( 'message' ) );

	if ( $name === '' || ! is_email( $email ) || $message === '' || mb_strlen( $message ) > 5000 ) {
		return new WP_REST_Response( array( 'is_valid' => false, 'code' => 'invalid_input' ), 400 );
	}
	if ( ! class_exists( 'GFAPI' ) ) {
		return new WP_REST_Response( array( 'is_valid' => false, 'code' => 'gravity_forms_missing' ), 500 );
	}

	$result = GFAPI::submit_form( $form_id, array(
		$fields['name']    => $name,
		$fields['company'] => $company,
		$fields['email']   => $email,
		$fields['message'] => $message,
	) );

	if ( is_wp_error( $result ) || empty( $result['is_valid'] ) ) {
		return new WP_REST_Response( array( 'is_valid' => false, 'code' => 'not_accepted' ), 400 );
	}

	set_transient( $ip_key, $count + 1, 10 * MINUTE_IN_SECONDS );
	return new WP_REST_Response( array( 'is_valid' => true ), 200 );
}

/* =====================================================================
 * PAKETI: ob izbiri paketa najprej izprazni košarico.
 * Vtičnik za naročnine ne dovoli dveh naročnin v isti košarici; če je stranka
 * prej kliknila drug paket, bi jo WordPress vrnil na domačo stran z napako.
 * 4438 = Free plan, 7349 = Display & Trust, 7339 = Growth plan
 * ===================================================================== */
add_filter( 'woocommerce_add_to_cart_validation', function ( $passed, $product_id ) {
	$plans = array( 4438, 7349, 7339 );
	if ( in_array( (int) $product_id, $plans, true ) && function_exists( 'WC' ) && WC()->cart && ! WC()->cart->is_empty() ) {
		WC()->cart->empty_cart();
	}
	return $passed;
}, 1, 2 );

/* =====================================================================
 * ZAŠČITA: javni seznam medijev in uporabnikov samo za prijavljene.
 * Brez tega lahko kdorkoli prek /wp-json/wp/v2/media dobi seznam vseh
 * videov (tudi izvirnikov brez vodnega žiga) in jih množično prenese.
 * Strani, pripomočka pri strankah (aboutbuzz/v1) in nove strani
 * (aboutbuzz-public/v1) to ne prizadene; admin deluje normalno.
 * ===================================================================== */
add_filter( 'rest_pre_dispatch', function ( $result, $server, $request ) {
	if ( is_user_logged_in() ) { return $result; }
	if ( preg_match( '#^/wp/v2/(media|users)(/|$)#', $request->get_route() ) ) {
		return new WP_Error( 'rest_forbidden', 'Not available.', array( 'status' => 401 ) );
	}
	return $result;
}, 10, 3 );

/* =====================================================================
 * VTIČNIK PRI STRANKAH (aboutbuzz/v1/stories/by-code): doda ODOBREN transkript.
 * Vtičnik od verzije 2.1.0 prebere polje "transcript" in ga izpiše v HTML,
 * da ga preberejo Google in AI iskalniki. Neodobrenih transkriptov ne doda
 * (abz_pub_transcript vrne prazno, dokler ni "Potrjeno za objavo").
 * Starejše verzije vtičnika polje prezrejo, zato je to varno za vse stranke.
 * ===================================================================== */
add_filter( 'rest_post_dispatch', function ( $result, $server, $request ) {
	if ( '/aboutbuzz/v1/stories/by-code' !== $request->get_route() ) { return $result; }
	if ( ! ( $result instanceof WP_REST_Response ) || 200 !== $result->get_status() ) { return $result; }
	if ( ! function_exists( 'abz_pub_transcript' ) ) { return $result; }
	$data = $result->get_data();
	if ( ! is_array( $data ) ) { return $result; }
	foreach ( $data as $i => $story ) {
		if ( ! is_array( $story ) || empty( $story['id'] ) || isset( $story['transcript'] ) ) { continue; }
		$tx = abz_pub_transcript( (int) $story['id'] );
		if ( '' !== $tx ) { $data[ $i ]['transcript'] = abz_pub_text( $tx, 6000 ); }
	}
	$result->set_data( $data );
	return $result;
}, 10, 3 );
