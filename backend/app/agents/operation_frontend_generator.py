def generate_operation_frontend():

    return '''
import React, { useState, useEffect } from "react";
import RelationshipSelect from "./RelationshipSelect";
import OperationResult from "./OperationResult";

const API =
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000/api";

const inputTypes = {
    integer: "number",
    float: "number",
    boolean: "checkbox",
    datetime: "datetime-local",
    date: "date",
    time: "time",
    string: "text",
    text: "text"
};

async function request(path, options = {}) {

    const response = await fetch(API + path, {
        ...options,
        headers: {
            "Content-Type": "application/json"
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            typeof data.detail === "string"
                ? data.detail
                : JSON.stringify(data.detail)
        );
    }

    return data;
}

export default function BusinessOperations({
    onComplete,
    refreshKey = 0
}) {

    const [operations, setOperations] = useState([]);
    const [entities, setEntities] = useState({});
    const [selected, setSelected] = useState("");
    const [form, setForm] = useState({});
    const [result, setResult] = useState(null);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState(false);

    useEffect(() => {

        Promise.all([
            request("/operations"),
            request("/entities")
        ])
        .then(([ops, definitions]) => {
            setOperations(ops);
            setEntities(definitions);
            setSelected(ops[0]?.name || "");
        })
        .catch(e => setError(e.message));

    }, []);

    const operation = operations.find(
        item => item.name === selected
    );

    const definition =
        entities[operation?.entity] || {};

    const fields = {};

    for (const item of operation?.inputs || []) {
        fields[item.name] = item;
    }

    for (const field of operation?.filter_fields || []) {

        if (!fields[field]) {
            fields[field] = {
                name: field,
                data_type: field === "id"
                    ? "integer"
                    : definition.fields?.[field] || "string",
                required: true
            };
        }
    }

    if (["status_transition", "numeric_adjustment"]
        .includes(operation?.operation_type)) {

        fields.id = {
            name: "id",
            data_type: "integer",
            required: true
        };
    }

    if (operation?.operation_type === "numeric_adjustment") {

        const target = operation.target_field;

        if (!fields[target]) {
            fields.amount = {
                name: "amount",
                data_type:
                    definition.fields?.[target] || "float",
                required: true
            };
        }
    }

    function selectOperation(name) {
        setSelected(name);
        setForm({});
        setResult(null);
        setError("");
    }

    async function execute(event) {

        event.preventDefault();

        setBusy(true);
        setError("");
        setResult(null);

        try {

            const payload = {};

            for (const [name, field] of Object.entries(fields)) {

                const value = form[name];

                if (field.data_type === "boolean") {
                    payload[name] = value ?? false;
                }
                else if (value !== undefined && value !== "") {
                    payload[name] = value;
                }
            }

            const response = await request(
                `/operations/${selected}`,
                {
                    method: "POST",
                    body: JSON.stringify(payload)
                }
            );

            setResult(response);

            if (onComplete) {
                onComplete();
            }

        } catch (e) {

            setError(e.message);

        } finally {

            setBusy(false);
        }
    }

    function displayLabel(item) {

        const labels = {
            send_reminder_notification:
                "Create Reminder Record",
            create_ehr_integration:
                "Register EHR Configuration",
            get_available_slots:
                "Retrieve Scheduled Appointments"
        };

        return labels[item.name] || item.label;
    }

    return (

        <section className="card panel business-panel">

            <div className="business-heading">

                <span className="business-tag">
                    AI-GENERATED WORKFLOWS
                </span>

                <h2>Business Operations</h2>

                <p>
                    Execute application-specific operations
                    generated from the project requirements.
                </p>

            </div>

            <div className="operation-grid">

                {operations.map(item => (

                    <button
                        type="button"
                        key={item.name}
                        disabled={busy}
                        className={
                            selected === item.name
                                ? "operation-button selected"
                                : "operation-button"
                        }
                        onClick={() =>
                            selectOperation(item.name)
                        }
                    >
                        {displayLabel(item)}
                    </button>

                ))}

            </div>

            {operation && (

                <div className="operation-form">

                    <h3>{displayLabel(operation)}</h3>

                    <p>{operation.description}</p>

                    <form onSubmit={execute}>

                        <div className="form-grid">

                            {Object.entries(fields).map(
                                ([name, field]) => (

                                <label key={name}>

                                    {name.replaceAll("_", " ")}

                                    {field.required ? " *" : ""}

                                    {(name === "id" || definition.relationships?.[name]) ? (
                                        <RelationshipSelect
                                            target={
                                                name === "id"
                                                    ? operation.entity
                                                    : definition.relationships[name]
                                            }
                                            label={
                                                entities[
                                                    name === "id"
                                                        ? operation.entity
                                                        : definition.relationships[name]
                                                ]?.label
                                            }
                                            value={form[name]}
                                            required={!!field.required}
                                            refreshKey={refreshKey}
                                            onChange={value =>
                                                setForm(previous => ({
                                                    ...previous,
                                                    [name]: value
                                                }))
                                            }
                                        />
                                    ) : (
                                    <input
                                        type={
                                            inputTypes[field.data_type]
                                            || "text"
                                        }
                                        step={
                                            field.data_type === "float"
                                                ? "any"
                                                : undefined
                                        }
                                        required={
                                            field.required &&
                                            field.data_type !== "boolean"
                                        }
                                        value={
                                            field.data_type === "boolean"
                                                ? undefined
                                                : form[name] ?? ""
                                        }
                                        checked={
                                            field.data_type === "boolean"
                                                ? !!form[name]
                                                : undefined
                                        }
                                        onChange={e =>
                                            setForm(previous => ({
                                                ...previous,
                                                [name]:
                                                    field.data_type === "boolean"
                                                        ? e.target.checked
                                                        : e.target.value
                                            }))
                                        }
                                    />
                                    )}

                                </label>

                            ))}

                        </div>

                        {!!operation.rules?.length && (

                            <div className="business-rules">

                                <strong>Business Rules</strong>

                                {operation.rules.map(
                                    (rule, index) => (
                                        <p key={index}>
                                            • {rule.message}
                                        </p>
                                    )
                                )}

                            </div>

                        )}

                        <button
                            type="submit"
                            disabled={busy}
                        >
                            {busy
                                ? "Executing..."
                                : "Execute Operation"}
                        </button>

                    </form>

                </div>

            )}

            {error && (
                <p className="error">{error}</p>
            )}

            {result && (
                <OperationResult
                    response={result}
                    operation={operations.find(
                        item => item.name === result.operation
                    )}
                    entities={entities}
                />
            )}

        </section>
    );
}
'''


def generate_operation_css():

    return """
.business-panel {
    border-top: 4px solid #2563eb;
    margin-bottom: 28px;
}

.business-tag {
    display: inline-block;
    color: #2563eb;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

.business-heading h2 {
    margin: 10px 0;
}

.operation-grid {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
    margin: 24px 0;
}

.operation-button {
    min-height: 55px;
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    font-weight: 600;
}

.operation-button.selected {
    background: #1d4ed8;
    color: white;
}

.operation-form {
    padding: 22px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}

.business-rules {
    background: #eff6ff;
    color: #1e40af;
    padding: 14px;
    border-radius: 8px;
    margin-bottom: 16px;
}

.business-rules p {
    margin: 6px 0;
    font-size: 13px;
}

.operation-result {
    margin-top: 20px;
    border: 1px solid #bbf7d0;
    padding: 18px;
    border-radius: 10px;
    background: #f0fdf4;
}

.operation-result pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    color: #14532d;
    font-size: 13px;
}

button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}
"""
