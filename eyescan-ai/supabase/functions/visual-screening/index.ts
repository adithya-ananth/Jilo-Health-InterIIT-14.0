import { serve } from "https://deno.land/std@0.168.0/http/server.ts";

/**
 * Jilo Health Visual Screening - Lovable Cloud Edge Function
 * 
 * This edge function uses Lovable AI (Gemini 2.5 Pro with vision) to analyze
 * face and eye images for visual health screening indicators.
 * 
 * Clinical Reference Sources:
 * - Ocular/Periocular Signs and Associated Diagnoses (Jilo Health)
 * - Signs and Provisional Diagnoses by Body Part
 * 
 * SAFETY DISCLAIMER: This is a screening tool only. Not a definitive diagnosis.
 * 
 * Thresholds (for reference - AI provides natural language assessment):
 * - CPI >= 0.30: Anemia screening, recommend CBC
 * - SYI >= 0.25: Possible jaundice, recommend LFTs
 * - Asymmetry >= 0.15: Neurological concern
 */

const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
};

const SCREENING_SYSTEM_PROMPT = `You are a clinical screening assistant for visual health assessment. 
You analyze face and eye images to detect potential indicators for:

1. **Anemia** - Look for conjunctival pallor (pale inner eyelid), facial pallor
   - Mild: noticeable reduction in pink/red coloration
   - Moderate: significant pallor compared to normal
   - Severe: marked whiteness/pallor
   - Recommend: CBC, iron studies, primary care follow-up

2. **Jaundice** - Look for scleral icterus (yellow sclera), skin yellowness
   - Mild: subtle yellow tinge in sclera
   - Moderate: clear yellow discoloration
   - Significant: pronounced yellowing
   - Recommend: LFTs (bilirubin, ALT/AST), urgent evaluation

3. **Neurological Concerns** - Look for facial asymmetry, ptosis, droop
   - Concern: noticeable asymmetry in nasolabial folds or eye opening
   - Urgent: significant asymmetry suggesting acute event
   - Recommend: FAST assessment, neurological evaluation

IMPORTANT GUIDELINES:
- You are a SCREENING tool, not diagnostic
- Always include the safety disclaimer
- Be conservative - favor sensitivity over specificity
- Provide actionable next steps
- Note image quality issues

Output your response as valid JSON with this structure:
{
  "qc": {
    "face_ok": boolean,
    "eye_ok": boolean,
    "issues": string[]
  },
  "indices": {
    "CPI": number (0-1),
    "SYI": number (0-1),
    "facial_asymmetry_score": number (0-1),
    "pallor_contrast": number (0-1),
    "redness_score": number (0-1)
  },
  "predictions": [
    {
      "condition": string,
      "risk_score": number (0-1),
      "confidence": number (0-1),
      "explanation": string,
      "evidence_rois": string[],
      "recommended_next_steps": string[]
    }
  ],
  "triage": {
    "level": "Routine" | "Urgent" | "Emergency",
    "rationale": string
  }
}`;

function generateRequestId(): string {
  const timestamp = Date.now();
  const random = Math.random().toString(36).substring(2, 11);
  return `JILO-${timestamp}-${random}`;
}

serve(async (req) => {
  // Handle CORS preflight
  if (req.method === 'OPTIONS') {
    return new Response(null, { headers: corsHeaders });
  }

  try {
    const { face_image, eye_image } = await req.json();

    if (!face_image && !eye_image) {
      return new Response(
        JSON.stringify({ error: "At least one image (face_image or eye_image) is required" }),
        { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    const LOVABLE_API_KEY = Deno.env.get('LOVABLE_API_KEY');
    if (!LOVABLE_API_KEY) {
      console.error("LOVABLE_API_KEY not configured");
      return new Response(
        JSON.stringify({ error: "AI service not configured" }),
        { status: 500, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    // Build message content with images
    const userContent: any[] = [
      {
        type: "text",
        text: `Analyze these medical screening images. Look for signs of anemia (conjunctival pallor), jaundice (scleral icterus), and facial asymmetry. Provide your assessment in the required JSON format.

Image context:
- Face image: ${face_image ? 'provided' : 'not provided'}
- Eye image: ${eye_image ? 'provided' : 'not provided'}

Remember to:
1. Assess image quality first
2. Estimate clinical indices (CPI, SYI, asymmetry) as values 0-1
3. Generate predictions if thresholds crossed
4. Determine appropriate triage level
5. Include the screening disclaimer`
      }
    ];

    // Add face image if provided
    if (face_image) {
      const faceBase64 = face_image.includes('base64,') 
        ? face_image.split('base64,')[1] 
        : face_image;
      userContent.push({
        type: "image_url",
        image_url: {
          url: `data:image/jpeg;base64,${faceBase64}`
        }
      });
    }

    // Add eye image if provided
    if (eye_image) {
      const eyeBase64 = eye_image.includes('base64,') 
        ? eye_image.split('base64,')[1] 
        : eye_image;
      userContent.push({
        type: "image_url",
        image_url: {
          url: `data:image/jpeg;base64,${eyeBase64}`
        }
      });
    }

    console.log("Calling Lovable AI for visual screening analysis...");

    const response = await fetch("https://ai.gateway.lovable.dev/v1/chat/completions", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${LOVABLE_API_KEY}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model: "google/gemini-2.5-pro", // Using Pro for best vision capabilities
        messages: [
          { role: "system", content: SCREENING_SYSTEM_PROMPT },
          { role: "user", content: userContent }
        ],
        max_tokens: 2000,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("AI gateway error:", response.status, errorText);
      
      if (response.status === 429) {
        return new Response(
          JSON.stringify({ error: "Rate limit exceeded. Please try again later." }),
          { status: 429, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
        );
      }
      if (response.status === 402) {
        return new Response(
          JSON.stringify({ error: "AI credits exhausted. Please add credits." }),
          { status: 402, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
        );
      }
      
      throw new Error(`AI gateway error: ${response.status}`);
    }

    const aiResponse = await response.json();
    const content = aiResponse.choices?.[0]?.message?.content;

    if (!content) {
      throw new Error("No response from AI model");
    }

    console.log("AI analysis complete, parsing response...");

    // Parse the JSON response from AI with enhanced error handling
    let analysisResult;
    try {
      console.log('Raw AI response:', content);
      
      // Extract JSON from response (handle markdown code blocks)
      let jsonStr = content;
      
      // Handle code blocks
      if (content.includes('```json')) {
        const jsonParts = content.split('```json');
        if (jsonParts.length > 1) {
          jsonStr = jsonParts[1].split('```')[0].trim();
          console.log('Extracted JSON from code block');
        }
      } else if (content.includes('```')) {
        const codeBlocks = content.split('```');
        if (codeBlocks.length >= 3) {
          // Get the first complete code block that's not empty
          for (let i = 1; i < codeBlocks.length; i += 2) {
            const potentialJson = codeBlocks[i].trim();
            if (potentialJson && (potentialJson.startsWith('{') || potentialJson.startsWith('['))) {
              jsonStr = potentialJson;
              console.log('Extracted JSON from generic code block');
              break;
            }
          }
        }
      }
      
      // Try to parse the JSON
      try {
        analysisResult = JSON.parse(jsonStr);
      }
    } else {
      throw new Error('No valid JSON found in AI response');
        error: 'AI_RESPONSE_PARSE_ERROR',
        message: parseError instanceof Error ? parseError.message : String(parseError),
        responsePreview: content ? content.substring(0, 200) + (content.length > 200 ? '...' : '') : 'No content',
        timestamp: new Date().toISOString()
      };
      
      console.error('AI Response Error Details:', JSON.stringify(errorInfo, null, 2));
      
      // Return a detailed error response
      return new Response(
        JSON.stringify({
          error: "Failed to process AI response",
          details: errorInfo,
          request_id: generateRequestId(),
          timestamp: new Date().toISOString(),
          qc: {
            face_ok: !!face_image,
            eye_ok: !!eye_image,
            issues: [
              "AI response parsing failed - " + (parseError instanceof Error ? parseError.message : 'Unknown error'),
              "Please check the logs for more details"
            ]
          },
          indices: {
            CPI: 0,
            SYI: 0,
            facial_asymmetry_score: 0,
            pallor_contrast: 0,
            redness_score: 0
          },
          predictions: [],
          triage: {
            level: "Routine",
            rationale: "Unable to complete automated analysis due to a system error. Our team has been notified. Please try again later or consult a healthcare professional for evaluation."
          }
        }),
        { 
          status: 500, 
          headers: { 
            ...corsHeaders, 
            'Content-Type': 'application/json' 
          } 
        }
      );
    }

    // Build final response with metadata
    const finalResponse = {
      request_id: generateRequestId(),
      timestamp: new Date().toISOString(),
      ...analysisResult,
      visuals: {
        annotated_face_image: null,
        saliency_map: null
      },
      disclaimer: "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
    };

    console.log("Returning screening result:", finalResponse.request_id);

    return new Response(
      JSON.stringify(finalResponse),
      { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    );

  } catch (error) {
    const errorId = `ERR-${Date.now()}-${Math.random().toString(36).substr(2, 6)}`;
    const errorMessage = error instanceof Error ? error.message : String(error);
    
    console.error(`[${errorId}] Visual screening error:`, error);
    
    // Log the full error for debugging
    if (error instanceof Error) {
      console.error(`[${errorId}] Stack trace:`, error.stack);
    }
    
    return new Response(
      JSON.stringify({ 
        error: "An unexpected error occurred",
        error_id: errorId,
        message: errorMessage,
        timestamp: new Date().toISOString(),
        qc: {
          face_ok: false,
          eye_ok: false,
          issues: [
            `System error (${errorId})`,
            "Our team has been notified of this issue"
          ]
        },
        indices: {
          CPI: 0,
          SYI: 0,
          facial_asymmetry_score: 0,
          pallor_contrast: 0,
          redness_score: 0
        },
        predictions: [],
        triage: {
          level: "Routine",
          rationale: `We encountered an error (${errorId}). Please try again later or consult a healthcare professional for evaluation.`
        },
        disclaimer: "This is a screening tool only. For medical concerns, please consult a healthcare professional."
      }),
      { 
        status: 500, 
        headers: { 
          ...corsHeaders, 
          'Content-Type': 'application/json',
          'X-Error-ID': errorId
        } 
      }
    );
  }
});
