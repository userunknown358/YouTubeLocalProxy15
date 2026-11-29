package com.viitube.proxy.proto;

/**
 * One button of a channel header (YouTube 17.03.38). The channel header message (class aepb,
 * extension 46407682 of the browse response header) has a repeated field 48 whose entries (class
 * aeox) hold a single extension, 65153809: a buttonRenderer (class aeoh). The signed-in account's
 * own channel page draws two of them under the name, EDIT CHANNEL and MANAGE VIDEOS. A
 * buttonRenderer carries the label as text runs in field 5 (same layout as android_full_next's
 * buttonRenderer); style (field 2) is set to BLUE_OUTLINE_STYLE so the buttons draw with the blue outline.
 */
public final class HeaderButtonProto extends ProtoMessage {

    /** buttonRenderer style enum (field 2) for the blue outlined look. Unverified guess: try 1, 5, 6 or 7 if it looks wrong. */
    public static final int BLUE_OUTLINE_STYLE = 7;

    /** browseEndpoint extension number (abwg {browseId = 2}), as in the top bar buttons. */
    private static final int BROWSE_ENDPOINT = 48687626;

    private final VideoListProto.TextRuns text;
    private final int iconType;
    private final String browseId;
    private final String label;

    public HeaderButtonProto(VideoListProto.TextRuns text) {
        this.text = text;
        this.iconType = 0;
        this.browseId = null;
        this.label = null;
    }

    private HeaderButtonProto(int iconType, String browseId, String label) {
        this.text = null;
        this.iconType = iconType;
        this.browseId = browseId;
        this.label = label;
    }

    /**
     * An icon-only header button (the own channel's cogwheel): buttonRenderer icon = field 8
     * {iconType = 1}, navigationEndpoint = field 9 {browseEndpoint {browseId}}, accessibility label =
     * field 10 (same layout as the top bar buttons in YoutubeiEndpoint.topbar).
     */
    public static HeaderButtonProto icon(int iconType, String browseId, String label) {
        return new HeaderButtonProto(iconType, browseId, label);
    }

    @Override
    public void writeTo(ProtoWriter writer) {
        ProtoWriter button = new ProtoWriter();            // aeoh buttonRenderer
        if (text != null) {
            button.writeInt32(2, BLUE_OUTLINE_STYLE);
            button.writeMessage(5, text);
        } else {
            ProtoWriter icon = new ProtoWriter();
            icon.writeInt32(1, iconType);
            button.writeBytes(8, icon.toByteArray());
            ProtoWriter browse = new ProtoWriter();
            browse.writeString(2, browseId);
            ProtoWriter endpoint = new ProtoWriter();
            endpoint.writeBytes(BROWSE_ENDPOINT, browse.toByteArray());
            button.writeBytes(9, endpoint.toByteArray());
            ProtoWriter accessibility = new ProtoWriter();
            accessibility.writeString(1, label);
            button.writeBytes(10, accessibility.toByteArray());
        }
        writer.writeBytes(65153809, button.toByteArray()); // aeox
    }

    @Override
    public void mergeFrom(ProtoReader reader) throws java.io.IOException {
        while (reader.hasMore()) reader.skip(reader.readTag());
    }
}
